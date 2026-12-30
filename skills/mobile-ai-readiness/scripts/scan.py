#!/usr/bin/env python3
"""
mobile-ai-readiness scanner.

Statically scans a native iOS, native Android or Kotlin Multiplatform repo and
scores how ready it is for AI coding agents, using a fixed 100-point rubric
(see references/rubric.md).

Usage:
    python3 scan.py <repo_path> [--build pass|fail|skip] [--tests pass|fail|skip]
                    [--out <dir>]

Without --build/--tests the "Build & test from CLI" area scores 0 and is
marked "not run". Run the suggested commands (printed in the report), then
re-run this script with the results to get the final score.

Writes <out>/ai-readiness.json and <out>/ai-readiness.md (default out: repo).
Standard library only.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", ".gradle", ".idea", "build", "Build", "DerivedData", "Pods",
    "Carthage", "node_modules", ".build", ".swiftpm", "fastlane", "vendor",
    ".kotlin", "xcuserdata",
}

LAYER_KEYWORDS = [
    ("domain", ["domain", "usecase", "usecases"]),
    ("data", ["data", "repository", "repositories", "network", "database", "persistence", "remote", "local"]),
    ("presentation", ["presentation", "ui", "screens"]),
    ("feature", ["feature", "features"]),
    ("app", ["app", "androidapp", "iosapp", "application", "android", "ios", "web", "desktop", "jvm", "wasm"]),
    ("core", ["core", "common", "shared", "designsystem", "util", "utils"]),
]

# Allowed dependency directions. Key may NOT depend on any value.
FORBIDDEN_DEPS = {
    "domain": {"data", "presentation", "feature", "app"},
    "data": {"presentation", "feature", "app"},
    "core": {"feature", "app"},
}

PLATFORM_IMPORT_RE = re.compile(r"^\s*import\s+(android\.|androidx\.|java\.|javax\.|platform\.|kotlinx\.cinterop)", re.M)

INJECTABLE_SUFFIXES = ("ViewModel", "UseCase", "Interactor", "Repository", "RepositoryImpl",
                       "DataSource", "Service", "Manager", "Store", "Client")


# ---------------------------------------------------------------- utilities

def walk_files(root, exts):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".xcassets")]
        for f in filenames:
            if f.endswith(exts):
                yield Path(dirpath) / f


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def strip_comments(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    return src


def rel(root, p):
    try:
        return str(Path(p).relative_to(root))
    except ValueError:
        return str(p)



def is_test_path(root, f):
    """True for test sources, judged only on the path inside the repo."""
    parts = rel(root, f).replace("\\", "/").split("/")
    dirs = [d.lower() for d in parts[:-1]]
    if any(d.endswith(("test", "tests", "spec")) for d in dirs):
        return True
    return Path(f).stem.endswith(("Test", "Tests", "Spec"))


def classify_layer(name_or_path):
    whole = re.sub(r"[^a-z0-9]", "", name_or_path.split("/")[-1].split(":")[-1].lower())
    for layer, kws in LAYER_KEYWORDS:
        if whole in kws:
            return layer
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name_or_path)
    parts = re.split(r"[/:\-_. ]", spaced.lower())
    parts = [p for p in parts if p]
    # most specific match wins: check from the last path segment backwards
    for part in reversed(parts):
        for layer, kws in LAYER_KEYWORDS:
            if part in kws or any(part.endswith(k) and len(k) > 3 for k in kws):
                return layer
    return "unknown"


def split_params(s):
    """Split a parameter list on top-level commas."""
    out, depth, cur = [], 0, ""
    for i, ch in enumerate(s):
        if ch in "(<[{":
            depth += 1
        elif ch in ")]}" or (ch == ">" and (i == 0 or s[i - 1] != "-")):
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return [p.strip() for p in out if p.strip()]


def balanced(src, start, open_ch="(", close_ch=")"):
    """Return the content between the bracket at src[start] and its match."""
    depth = 0
    for i in range(start, len(src)):
        if src[i] == open_ch:
            depth += 1
        elif src[i] == close_ch:
            depth -= 1
            if depth == 0:
                return src[start + 1:i], i
    return src[start + 1:], len(src)


def base_type(t):
    t = t.strip()
    t = re.sub(r"^(any|some|inout)\s+", "", t)
    t = t.rstrip("?!")
    t = re.sub(r"<.*>", "", t)
    t = t.split(".")[-1]
    return t.strip("() ")


# ---------------------------------------------------------------- detection

def detect_stack(root):
    has_gradle = any((root / f).exists() for f in ("settings.gradle", "settings.gradle.kts"))
    gradle_files = list(walk_files(root, ("build.gradle", "build.gradle.kts")))
    kmp = False
    for g in gradle_files:
        s = read(g)
        if re.search(r'kotlin\("multiplatform"\)|org\.jetbrains\.kotlin\.multiplatform|kotlinMultiplatform|libs\.plugins\.kotlin\.multiplatform', s):
            kmp = True
            break
    if not kmp:
        for d, dirs, _ in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            if "commonMain" in dirs:
                kmp = True
                break
    xcodeprojs = [p for p in root.rglob("*.xcodeproj") if not any(s in p.parts for s in SKIP_DIRS)]
    packages = [p for p in walk_files(root, ("Package.swift",))]
    swift_files = sum(1 for _ in walk_files(root, (".swift",)))
    kt_files = sum(1 for _ in walk_files(root, (".kt",)))
    stack = []
    if kmp:
        stack.append("kmp")
    elif has_gradle or kt_files:
        stack.append("android")
    if xcodeprojs or packages or swift_files:
        stack.append("ios")
    return {
        "platforms": stack,
        "gradle": has_gradle,
        "xcodeprojs": [rel(root, p) for p in xcodeprojs],
        "swift_packages": [rel(root, p) for p in packages],
        "swift_files": swift_files,
        "kotlin_files": kt_files,
    }


def gradle_modules(root):
    settings = None
    for f in ("settings.gradle.kts", "settings.gradle"):
        if (root / f).exists():
            settings = read(root / f)
            break
    if settings is None:
        return {}
    settings = strip_comments(settings)
    names = set()
    for m in re.finditer(r'\binclude\b\s*\(?([^)\n]*)\)?', settings):
        for n in re.findall(r'["\'](:?[\w\-:.]+)["\']', m.group(1)):
            names.add(n if n.startswith(":") else ":" + n)
    modules = {}
    for n in sorted(names):
        path = root / n.strip(":").replace(":", "/")
        modules[n] = {"name": n, "path": path, "kind": "gradle"}
    # projectDir overrides
    for m in re.finditer(r'project\(["\'](:[\w\-:.]+)["\']\)\.projectDir\s*=\s*(?:file\()?["\']([^"\']+)', settings):
        if m.group(1) in modules:
            modules[m.group(1)]["path"] = (root / m.group(2)).resolve()
    return modules


def gradle_deps(module):
    deps = set()
    for f in ("build.gradle.kts", "build.gradle"):
        p = module["path"] / f
        if p.exists():
            s = strip_comments(read(p))
            deps.update(re.findall(r'project\(\s*(?:path\s*=\s*)?["\'](:[\w\-:.]+)["\']', s))
            for acc in re.findall(r'projects\.([\w.]+)', s):
                # typesafe accessors: projects.feature.login -> :feature:login (camelCase -> kebab)
                parts = [re.sub(r"(?<!^)([A-Z])", r"-\1", x).lower() for x in acc.split(".")]
                deps.add(":" + ":".join(parts))
    return deps


def swift_modules(root, detect):
    """Local SPM targets + Xcode app as one module each."""
    modules = {}
    for pkg in detect["swift_packages"]:
        pkg_path = root / pkg
        s = strip_comments(read(pkg_path))
        for m in re.finditer(r'\.(target|testTarget|executableTarget)\s*\(\s*name:\s*"([^"]+)"([^)]*?path:\s*"([^"]+)")?', s):
            kind, name = m.group(1), m.group(2)
            if kind == "testTarget":
                continue
            path = pkg_path.parent / (m.group(4) or f"Sources/{name}")
            modules[name] = {"name": name, "path": path, "kind": "spm"}
    for xp in detect["xcodeprojs"]:
        name = Path(xp).stem
        if name not in modules:
            modules[name] = {"name": name, "path": (root / xp).parent / name if ((root / xp).parent / name).is_dir() else (root / xp).parent, "kind": "xcode-app"}
    return modules


def swift_deps(module, all_names):
    deps = set()
    if not module["path"].is_dir():
        return deps
    for f in walk_files(module["path"], (".swift",)):
        for imp in re.findall(r"^\s*(?:@testable\s+)?import\s+(\w+)", read(f), flags=re.M):
            if imp in all_names and imp != module["name"]:
                deps.add(imp)
    return deps


# ---------------------------------------------------------------- code facts

def collect_types(root):
    """Declared protocols/interfaces vs concrete types across the repo."""
    abstract, concrete = set(), set()
    for f in walk_files(root, (".kt",)):
        s = strip_comments(read(f))
        abstract.update(re.findall(r"\b(?:fun\s+)?interface\s+(\w+)", s))
        abstract.update(re.findall(r"\babstract\s+class\s+(\w+)", s))
        abstract.update(re.findall(r"\bsealed\s+(?:class|interface)\s+(\w+)", s))
        for m in re.finditer(r"^[ \t]*((?:\w+[ \t]+)*)class[ \t]+(\w+)", s, flags=re.M):
            mods = m.group(1)
            if any(x in mods for x in ("data", "enum", "value", "abstract", "sealed", "annotation")):
                continue
            concrete.add(m.group(2))
    for f in walk_files(root, (".swift",)):
        s = strip_comments(read(f))
        abstract.update(re.findall(r"\bprotocol\s+(\w+)", s))
        concrete.update(re.findall(r"\b(?:final\s+)?class\s+(\w+)", s))
        # structs with "Service/Repository/..." names are concrete deps; plain model structs are not injected
        for n in re.findall(r"\bstruct\s+(\w+)", s):
            if n.endswith(INJECTABLE_SUFFIXES):
                concrete.add(n)
    concrete -= abstract
    return abstract, concrete


def kotlin_injection_violations(root, concrete, known):
    out, checked = [], 0
    for f in walk_files(root, (".kt",)):
        if is_test_path(root, f):
            continue
        s = strip_comments(read(f))
        for m in re.finditer(r"\bclass\s+(\w+)\s*(?:<[^>]*>)?\s*(?:@\w+\s*)*(?:(?:private|internal|public|protected)\s+)?(?:constructor\s*)?\(", s):
            cls = m.group(1)
            if not cls.endswith(INJECTABLE_SUFFIXES):
                continue
            params, _ = balanced(s, m.end() - 1)
            for p in split_params(params):
                mt = re.search(r":\s*([\w.<>?, ]+)", p)
                if not mt:
                    continue
                t = base_type(mt.group(1))
                if t in known:
                    checked += 1
                if t in concrete:
                    out.append({"file": rel(root, f), "type": cls, "dependency": t})
    return out, checked


def swift_injection_violations(root, concrete, known):
    out, checked = [], 0
    for f in walk_files(root, (".swift",)):
        if is_test_path(root, f):
            continue
        s = strip_comments(read(f))
        for m in re.finditer(r"\b(?:final\s+)?(?:class|struct|actor)\s+(\w+)[^{]*\{", s):
            cls = m.group(1)
            if not cls.endswith(INJECTABLE_SUFFIXES):
                continue
            body, _ = balanced(s, m.end() - 1, "{", "}")
            for im in re.finditer(r"\binit\s*\(", body):
                params, _ = balanced(body, im.end() - 1)
                for p in split_params(params):
                    mt = re.search(r":\s*(.+?)(?:=.*)?$", p)
                    if not mt:
                        continue
                    t = base_type(mt.group(1))
                    if t in known:
                        checked += 1
                    if t in concrete:
                        out.append({"file": rel(root, f), "type": cls, "dependency": t})
    return out, checked


SWIFT_PROP_RE = re.compile(r"^\s*(?:@[\w.]+(?:\([^)]*\))?\s+)*(?:(?:private|fileprivate|internal|public)(?:\(set\))?\s+)*(?:let|var)\s+(\w+)\s*(?::\s*([^={\n]+))?")


def swift_screens(root):
    """SwiftUI screens: View structs named *Screen, or Views that own a ViewModel."""
    screens = []
    for f in walk_files(root, (".swift",)):
        if is_test_path(root, f) or "preview" in f.name.lower():
            continue
        s = strip_comments(read(f))
        for m in re.finditer(r"\bstruct\s+(\w+)\s*:\s*[^{]*\bView\b[^{]*\{", s):
            name = m.group(1)
            body, _ = balanced(s, m.end() - 1, "{", "}")
            # top-level lines only (depth 0 inside the struct body)
            props, depth, line = [], 0, ""
            for ch in body:
                if ch == "\n":
                    if depth == 0:
                        pm = SWIFT_PROP_RE.match(line)
                        if pm and pm.group(1) != "body" and "{" not in line.split("=")[0]:
                            props.append({"name": pm.group(1), "type": (pm.group(2) or "").strip()})
                    line = ""
                    continue
                if ch == "{":
                    if depth == 0:
                        pm = SWIFT_PROP_RE.match(line)
                        # computed property `var x: T {` is not stored; skip
                    depth += 1
                elif ch == "}":
                    depth -= 1
                if depth == 0:
                    line += ch
            owns_vm = any(re.match(r"^\w*ViewModel\b", p["type"]) or (p["name"].lower() == "viewmodel") for p in props)
            if not (name.endswith("Screen") or owns_vm):
                continue
            ok = len(props) == 1 and owns_vm
            screens.append({"platform": "ios", "file": rel(root, f), "name": name,
                            "properties": [p["name"] for p in props], "compliant": ok})
    return screens


def kotlin_screens(root):
    """Compose screens: @Composable funs named *Screen, or ones taking a ViewModel."""
    screens = []
    for f in walk_files(root, (".kt",)):
        if is_test_path(root, f) or "preview" in f.name.lower():
            continue
        s = strip_comments(read(f))
        for m in re.finditer(r"@Composable\s+(?:(?:private|internal|public)\s+)?fun\s+(\w+)\s*\(", s):
            name = m.group(1)
            params, _ = balanced(s, m.end() - 1)
            plist = split_params(params)
            # Modifier is a layout concern, not screen state; it is not counted.
            counted = [p for p in plist if not re.search(r":\s*Modifier\b", p)]
            owns_vm = any(re.search(r":\s*\w*ViewModel\b(?!\s*[>,])", p) for p in counted)
            if not (name.endswith("Screen") or owns_vm):
                continue
            if name.endswith("Preview"):
                continue
            ok = len(counted) == 1 and owns_vm
            screens.append({"platform": "android", "file": rel(root, f), "name": name,
                            "properties": [re.sub(r"^(?:@\w+(?:\([^)]*\))?\s*)*", "", p).split(":")[0].strip() for p in counted], "compliant": ok})
    return screens


def viewmodels_and_usecases(root):
    found = []
    for f in walk_files(root, (".kt", ".swift")):
        if is_test_path(root, f):
            continue
        s = strip_comments(read(f))
        for n in re.findall(r"\b(?:class|struct|actor)\s+(\w+(?:ViewModel|UseCase|Interactor))\b", s):
            found.append({"name": n, "file": rel(root, f)})
    return found


def test_files(root):
    names = []
    for f in walk_files(root, (".kt", ".swift")):
        if is_test_path(root, f):
            names.append(f)
    return names


NON_VM_OBSERVABLES = ("Navigation", "Navigator", "Router", "Coordinator", "Manager", "Service",
                      "Store", "Settings", "Session", "Provider", "Handler", "State", "Model")


def supertypes(src):
    """Yield (type name, supertype list text) for Kotlin and Swift declarations."""
    for m in re.finditer(r"\b(?:class|struct|actor)\s+(\w+)\s*(?:<[^>{]*>)?", src):
        i = m.end()
        # skip Kotlin annotations / visibility / constructor keyword + primary constructor
        rest = src[i:i + 400]
        k = re.match(r"\s*(?:@\w+(?:\([^)]*\))?\s*)*(?:(?:private|internal|public|protected)\s+)?(?:constructor\s*)?", rest)
        j = i + (k.end() if k else 0)
        if j < len(src) and src[j] == "(":
            _, end = balanced(src, j)
            j = end + 1
        tail = src[j:j + 300]
        sm = re.match(r"\s*:\s*([^{\n]*)", tail)
        if sm:
            yield m.group(1), sm.group(1)


def view_naming(root):
    """Naming consistency for ViewModels and repositories."""
    issues, total = [], 0
    for f in walk_files(root, (".kt", ".swift")):
        if is_test_path(root, f):
            continue
        s = strip_comments(read(f))
        # Kotlin: class X(...) : ViewModel()
        for m in re.finditer(r"\bclass\s+(\w+)[^{\n]*:\s*[^{\n]*\bViewModel\(\)", s):
            total += 1
            if not m.group(1).endswith("ViewModel"):
                issues.append({"file": rel(root, f), "name": m.group(1), "expected": "*ViewModel"})
        # Swift: class X: ObservableObject / @Observable class X
        for m in re.finditer(r"(?:@Observable\s+(?:final\s+)?class\s+(\w+))|(?:class\s+(\w+)\s*:\s*[^{]*ObservableObject)", s):
            n = m.group(1) or m.group(2)
            if n.endswith(NON_VM_OBSERVABLES):
                continue
            total += 1
            if not n.endswith("ViewModel"):
                issues.append({"file": rel(root, f), "name": n, "expected": "*ViewModel"})
        # implementations of *Repository interfaces/protocols (supertype list only)
        for impl, supers in supertypes(s):
            for iface in re.findall(r"\b(\w+Repository)\b", supers):
                if impl == iface:
                    continue
                total += 1
                if "Repository" not in impl:
                    issues.append({"file": rel(root, f), "name": impl, "expected": f"{iface}Impl / Default{iface}"})
    return total, issues


def lint_config(root, platforms):
    found = {}
    files = {p.name for p in root.iterdir()} if root.is_dir() else set()
    gradle_text = " ".join(read(g) for g in walk_files(root, ("build.gradle", "build.gradle.kts", "libs.versions.toml")))
    if platforms and ("android" in platforms or "kmp" in platforms):
        found["detekt"] = "detekt" in gradle_text or any("detekt" in f for f in files) or bool(list(root.rglob("detekt*.yml")))
        found["ktlint"] = "ktlint" in gradle_text or "spotless" in gradle_text
    if "ios" in platforms:
        found["swiftlint"] = bool([p for p in root.rglob(".swiftlint.yml") if not any(s in p.parts for s in SKIP_DIRS)])
        found["swiftformat"] = bool([p for p in root.rglob(".swiftformat") if not any(s in p.parts for s in SKIP_DIRS)])
    return found


def di_frameworks(root):
    fw = set()
    gradle_text = " ".join(read(g) for g in walk_files(root, ("build.gradle", "build.gradle.kts", "libs.versions.toml")))
    if re.search(r"hilt", gradle_text, re.I):
        fw.add("Hilt")
    elif re.search(r"dagger", gradle_text, re.I):
        fw.add("Dagger")
    if re.search(r"koin", gradle_text, re.I):
        fw.add("Koin")
    if re.search(r"kotlin-inject|kotlininject", gradle_text, re.I):
        fw.add("kotlin-inject")
    swift_deps_text = " ".join(read(p) for p in walk_files(root, ("Package.swift", "Package.resolved", "Podfile", "project.pbxproj")))
    for name, pat in (("Factory", r"hmlongco/Factory|\"Factory\""), ("Swinject", r"Swinject"),
                      ("Resolver", r"hmlongco/Resolver"), ("Needle", r"uber/needle"),
                      ("swift-dependencies", r"swift-dependencies")):
        if re.search(pat, swift_deps_text):
            fw.add(name)
    return sorted(fw)


def kmp_checks(root):
    platform_imports, expect_misplaced = [], []
    for f in walk_files(root, (".kt",)):
        p = str(f).replace("\\", "/")
        if "/commonMain/" not in p:
            continue
        s = read(f)
        layer = classify_layer(p)
        if layer == "domain" and PLATFORM_IMPORT_RE.search(s):
            platform_imports.append(rel(root, f))
        if re.search(r"^\s*expect\s+(class|fun|object|val|interface)", s, re.M):
            if layer == "domain" or f.stem.endswith("ViewModel"):
                expect_misplaced.append(rel(root, f))
    return {"domain_platform_imports": platform_imports, "expect_in_wrong_layer": expect_misplaced}


def ios_interop(root):
    t = " ".join(read(g) for g in walk_files(root, ("build.gradle", "build.gradle.kts", "libs.versions.toml", "gradle.properties")))
    out = []
    if re.search(r"co\.touchlab\.skie|\bskie\b", t, re.I):
        out.append("SKIE")
    if re.search(r"swiftExport|swift-export", t):
        out.append("Swift Export")
    if re.search(r"moko[:\-.]mvvm|dev\.icerock\.moko:mvvm", t):
        out.append("moko-mvvm (cStateFlow bindings)")
    if re.search(r"KMP-NativeCoroutines|nativecoroutines", t, re.I):
        out.append("KMP-NativeCoroutines")
    return out


SENSITIVE_RE = re.compile(r"auth|login|payment|billing|checkout|purchase|subscription|wallet|account|keychain|crypto", re.I)


def sensitive_areas(root, modules):
    """Modules or top-level packages touching auth, payments or user data: human review required."""
    hits = {m for m in modules if SENSITIVE_RE.search(m)}
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for d in dirnames:
            if SENSITIVE_RE.fullmatch(d) or re.fullmatch(r"(auth|payments?|billing|checkout)\w*", d, re.I):
                hits.add(rel(root, Path(dirpath) / d))
    return sorted(hits)[:20]


def context_files(root, modules):
    def find_ctx(d):
        out = []
        for n in ("CLAUDE.md", "AGENTS.md"):
            if (Path(d) / n).exists():
                out.append(Path(d) / n)
        return out

    root_files = find_ctx(root)
    per_module = {}
    for name, m in modules.items():
        if Path(m["path"]).resolve() == root.resolve():
            continue
        # check module dir and, for SPM, the package dir
        cand = find_ctx(m["path"])
        per_module[name] = [rel(root, c) for c in cand]

    def info(p):
        t = read(p)
        return {"file": rel(root, p), "lines": t.count("\n") + 1,
                "mentions_reference_example": bool(re.search(r"reference|example|copy the pattern|follow the pattern", t, re.I))}

    all_files = root_files + [root / c for v in per_module.values() for c in v]
    return {"root": [info(p) for p in root_files],
            "modules": per_module,
            "details": [info(p) for p in all_files]}


ROLE_PACKAGES = {
    "domain": {"domain", "usecases", "use_cases", "usecase", "use_case", "interactors"},
    "data": {"data", "repositories", "repository", "datasource", "datasources", "data_sources", "network", "remote", "api"},
    "presentation": {"viewmodels", "viewmodel", "presentation", "ui", "screens"},
}
# a package of this role must not import a package of these roles
ROLE_FORBIDDEN = {
    "domain": {"presentation"},
    "data": {"presentation", "domain_usecases"},
}


def role_of(segments):
    # an explicit domain/ or data/ folder wins: domain/repository/ holds interfaces, not data code
    for seg in reversed(segments):
        if seg in ("domain", "data"):
            return seg, seg
    for seg in reversed(segments):
        for role, names in ROLE_PACKAGES.items():
            if seg in names:
                return role, seg
    return None, None


def package_layering(root):
    """Layering by package inside modules: `domain/` + `data/`, or role packages
    (`use_cases/`, `repositories/`, `viewmodels/`) as in feature-first KMP setups."""
    has, style = set(), set()
    violations = []
    for f in walk_files(root, (".kt",)):
        if is_test_path(root, f):
            continue
        segs = [x.lower() for x in rel(root, f).replace("\\", "/").split("/")[:-1]]
        role, seg = role_of(segs)
        if role not in ("domain", "data"):
            continue
        has.add(role)
        style.add("domain/data" if seg in ("domain", "data") else "role")
        for imp in re.findall(r"^\s*import\s+([\w.]+)", read(f), flags=re.M):
            parts = imp.lower().split(".")[:-1]
            irole, iseg = role_of(parts)
            bad = irole == "presentation" or (role == "data" and irole == "domain" and iseg != "domain")
            if role == "domain" and seg == "domain" and irole == "data":
                bad = True
            if bad:
                violations.append({"file": rel(root, f), "layer": role, "imports": imp})
                break
    return {"layers": sorted(has), "style": "domain/data" if "domain/data" in style else ("role" if style else "none"),
            "violations": violations}


def feature_folders(root):
    """Largest number of feature sub-folders under a feature/ui/screens folder."""
    best = 0
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if Path(dirpath).name.lower() in ("feature", "features", "ui", "screens", "presentation", "scenes", "modules"):
            if is_test_path(root, Path(dirpath) / "x"):
                continue
            subs = [d for d in dirnames if d.lower() not in ("theme", "components", "common", "util", "utils", "shared", "base")]
            best = max(best, len(subs))
    return best


def most_changed_modules(root, modules, n=10):
    """Up to n modules ranked by git changes (last 500 commits); falls back to file count."""
    import subprocess
    counts = defaultdict(int)
    paths = {name: rel(root, m["path"]).replace("\\", "/").rstrip("/") + "/" for name, m in modules.items()
             if Path(m["path"]).resolve() != root.resolve()}
    try:
        out = subprocess.run(["git", "-C", str(root), "log", "-n", "500", "--name-only", "--pretty=format:"],
                             capture_output=True, text=True, timeout=30).stdout
        commits = int(subprocess.run(["git", "-C", str(root), "rev-list", "--count", "HEAD"],
                                     capture_output=True, text=True, timeout=10).stdout.strip() or 0)
    except Exception:
        out, commits = "", 0
    source = "git"
    if commits >= 20:
        for line in out.splitlines():
            for name, pre in paths.items():
                if line.startswith(pre):
                    counts[name] += 1
    if not counts:
        source = "file count"
        for name, m in modules.items():
            if name in paths and Path(m["path"]).is_dir():
                counts[name] = sum(1 for _ in walk_files(m["path"], (".kt", ".swift")))
    ranked = sorted(counts, key=lambda k: -counts[k])[:n]
    return ranked, source


# ---------------------------------------------------------------- commands

def suggested_commands(root, detect, modules):
    cmds = {"build": [], "test": []}
    if detect["gradle"]:
        gw = "./gradlew" if (root / "gradlew").exists() else "gradle"
        if "kmp" in detect["platforms"]:
            cmds["build"].append(f"{gw} assemble")
            cmds["test"].append(f"{gw} allTests")
        else:
            cmds["build"].append(f"{gw} assembleDebug")
            cmds["test"].append(f"{gw} testDebugUnitTest")
    if "ios" in detect["platforms"]:
        if detect["xcodeprojs"] or list(root.glob("*.xcworkspace")):
            ws = list(root.glob("*.xcworkspace"))
            target = f"-workspace {ws[0].name}" if ws else f"-project {detect['xcodeprojs'][0]}"
            cmds["build"].append(f"xcodebuild {target} -list   # then pick the app scheme")
            cmds["build"].append(f"xcodebuild {target} -scheme <Scheme> -destination 'generic/platform=iOS Simulator' build")
            cmds["test"].append(f"xcodebuild {target} -scheme <Scheme> -destination 'platform=iOS Simulator,name=<Simulator>' test")
        for pkg in detect["swift_packages"]:
            d = str(Path(pkg).parent) or "."
            cmds["test"].append(f"swift test --package-path {d}   # only if the package builds for macOS")
    return cmds


# ---------------------------------------------------------------- scoring

def strict(ratio, pts):
    """Proportional but strict: 95% compliant keeps ~90% of points, 50% keeps 25%."""
    return round(pts * max(0.0, min(1.0, ratio)) ** 2)


def score(facts, build, tests):
    areas = []
    mods = facts["modules"]
    layers = defaultdict(list)
    for m in mods:
        layers[m["layer"]].append(m["name"])
    plats = set(facts["stack"]["platforms"])
    code_modules = [m for m in mods if m["layer"] != "app" and not m.get("is_root")]

    # 1. Modularisation (25)
    feat = len(layers["feature"])
    small = len(code_modules) < 12
    if feat >= 2:
        pts_feat, feat_how = 8, "modules"
    elif small and facts["feature_folders"] >= 2:
        pts_feat, feat_how = 6, "folders (allowed under 12 modules)"
    elif feat == 1:
        pts_feat, feat_how = 4, "one module"
    else:
        pts_feat, feat_how = 0, "none"
    pkg = facts["package_layering"]
    has_domain, has_data = bool(layers["domain"]), bool(layers["data"])
    if has_domain and has_data:
        pts_layers, layer_how = 9, "modules"
    elif {"domain", "data"} <= set(pkg["layers"]) and pkg["style"] == "domain/data":
        pts_layers, layer_how = (7 if not pkg["violations"] else 5), "packages"
    elif {"domain", "data"} <= set(pkg["layers"]):
        # role packages (use_cases/, repositories/): real separation, but repository
        # interfaces and implementations aren't split, so one point less
        pts_layers, layer_how = (6 if not pkg["violations"] else 4), "role packages"
    elif has_domain or has_data:
        pts_layers, layer_how = 5, "partial modules"
    elif pkg["layers"]:
        pts_layers, layer_how = 3, "partial packages"
    else:
        pts_layers, layer_how = 0, "none"
    viol = facts["layer_violations"]
    pkg_layered = layer_how in ("packages", "role packages")
    if len(mods) > 1 or pkg_layered:
        n_viol = len(viol) + (len(pkg["violations"]) if pkg_layered else 0)
        pts_dir = max(0, 8 - 2 * n_viol)
    else:
        n_viol, pts_dir = len(viol), 0
    if "kmp" in plats:
        k = facts["kmp"]
        pts_dir = max(0, pts_dir - 2 * len(k["domain_platform_imports"]) - 1 * len(k["expect_in_wrong_layer"]))
    areas.append({"area": "Modularisation", "max": 25, "score": pts_feat + pts_layers + pts_dir,
                  "detail": {"feature_modules": feat, "features_by": feat_how, "pts_feat": pts_feat,
                             "domain_modules": layers["domain"], "data_modules": layers["data"],
                             "layers_by": layer_how, "pts_layers": pts_layers, "layer_violations": n_viol}})

    # 2. Architecture consistency (20) -- strict, proportional
    screens = facts["screens"]
    bad_screens = [s for s in screens if not s["compliant"]]
    pts_screen = strict(1 - len(bad_screens) / len(screens), 8) if screens else 0
    inj, checked = facts["injection_violations"], facts["injection_checked"]
    pts_inj = strict(1 - len(inj) / checked, 8) if checked else 8
    di = facts["di_frameworks"]
    expected_max = (1 if plats & {"android", "kmp"} else 0) + (1 if "ios" in plats else 0)
    pts_di = 4 if len(di) <= max(1, expected_max) else 1
    areas.append({"area": "Architecture consistency", "max": 20, "score": pts_screen + pts_inj + pts_di,
                  "detail": {"screens": f"{len(screens) - len(bad_screens)}/{len(screens)} compliant", "pts_screen": pts_screen,
                             "injection": f"{checked - len(inj)}/{checked} through a protocol/interface", "pts_inj": pts_inj,
                             "di_frameworks": di}})

    # 3. Agent context (15)
    ctx = facts["context"]
    pts_root = 4 if ctx["root"] else 0
    focus = facts["context_focus"]["modules"]
    covered = sum(1 for n in focus if ctx["modules"].get(n))
    cov = covered / len(focus) if focus else (1.0 if ctx["root"] else 0)
    pts_cov = round(7 * cov)
    details = ctx["details"]
    root_files = {d["file"] for d in ctx["root"]}
    if details:
        too_long = [d for d in details if (d["file"] in root_files and d["lines"] > 200) or (d["file"] not in root_files and d["lines"] > 60)]
        pts_len = 2 if not too_long else 1 if len(too_long) < len(details) else 0
        refs = [d["mentions_reference_example"] for d in details]
        pts_ref = 2 if all(refs) else 1 if any(refs) else 0
    else:
        pts_len = pts_ref = 0
    areas.append({"area": "Agent context", "max": 15, "score": pts_root + pts_cov + pts_len + pts_ref,
                  "detail": {"root_file": bool(ctx["root"]),
                             "modules_with_context": f"{covered}/{len(focus)} of the most-changed modules ({facts['context_focus']['ranked_by']})"}})

    # 4. Build & test from CLI (15) -- skipped parts are left out of the total
    b_max = 0 if build == "skip" else 8
    t_max = 0 if tests == "skip" else 7
    skipped = [x for x, v in (("build", build), ("tests", tests)) if v == "skip"]
    areas.append({"area": "Build & test from CLI", "max": b_max + t_max,
                  "score": (8 if build == "pass" else 0) + (7 if tests == "pass" else 0),
                  "skipped_points": 15 - b_max - t_max, "skipped": skipped,
                  "detail": {"build": build, "tests": tests}})

    # 5. Domain & ViewModel tests (10)
    targets = facts["testable"]
    tested = [t for t in targets if t["tested"]]
    pts_tests = round(10 * len(tested) / len(targets)) if targets else 0
    areas.append({"area": "Domain & ViewModel tests", "max": 10, "score": pts_tests,
                  "detail": {"covered": f"{len(tested)}/{len(targets)}"}})

    # 6. Lint (10) -- weighted by each platform's share of the code
    lint = facts["lint"]
    kt, sw = facts["stack"]["kotlin_files"], facts["stack"]["swift_files"]
    weights = []
    if plats & {"android", "kmp"}:
        weights.append((kt, bool(lint.get("detekt") or lint.get("ktlint"))))
    if "ios" in plats:
        weights.append((sw, bool(lint.get("swiftlint") or lint.get("swiftformat"))))
    tot = sum(w for w, _ in weights)
    pts_lint = round(10 * sum(w for w, ok in weights if ok) / tot) if tot else 0
    areas.append({"area": "Lint & format", "max": 10, "score": pts_lint,
                  "detail": {**lint, "kotlin_files": kt, "swift_files": sw}})

    # 7. Naming (5)
    total, issues = facts["naming"]["total"], facts["naming"]["issues"]
    screen_named = [s for s in screens if s["name"].endswith("Screen")]
    n_total = total + len(screens)
    n_ok = (total - len(issues)) + len(screen_named)
    pts_naming = round(5 * n_ok / n_total) if n_total else 0
    areas.append({"area": "Naming", "max": 5, "score": pts_naming,
                  "detail": {"checked": n_total, "inconsistent": n_total - n_ok}})
    return areas


def top_fixes(facts, areas, build, tests):
    """Ranked by points recoverable."""
    fixes = []
    a = {x["area"]: x for x in areas}

    def add(points, text):
        if points > 0:
            fixes.append((points, text))

    m = a["Modularisation"]["detail"]
    if m["pts_feat"] < 8:
        add(8 - m["pts_feat"], "Split features into their own modules (e.g. `:feature:login` on Gradle, `FeatureLogin` as an SPM target) so an agent can work inside one feature without loading the rest of the app.")
    if m["pts_layers"] < 9 and m["layers_by"] == "role packages":
        add(9 - m["pts_layers"], "Layers are split by role packages (`use_cases/`, `repositories/`). Next step: move repository interfaces into a domain package or module and implementations into data, so the boundary is enforced.")
    elif m["pts_layers"] < 9 and m["layers_by"] != "packages":
        add(9 - m["pts_layers"], "Separate `domain` and `data` layers into their own modules. Domain holds use cases and repository protocols/interfaces; data holds the implementations.")
    for v in facts["package_layering"]["violations"][:3] if m["layers_by"] in ("packages", "role packages") else []:
        add(2, f"`{v['file']}` is {v['layer']} code but imports `{v['imports']}`. Move the dependency behind an interface in domain.")
    for v in facts["layer_violations"][:3]:
        add(2, f"Remove the dependency `{v['from']}` → `{v['to']}` ({v['from_layer']} must not depend on {v['to_layer']}).")
    for f in facts["kmp"]["domain_platform_imports"][:3]:
        add(2, f"`{f}` is shared domain code but imports a platform API. Move that code to a data/platform module behind an interface.")
    for f in facts["kmp"]["expect_in_wrong_layer"][:3]:
        add(1, f"`{f}` declares `expect` outside data/platform code. Replace it with an interface implemented per platform.")
    bad = [s for s in facts["screens"] if not s["compliant"]]
    if bad:
        names = ", ".join(f"`{s['name']}` ({len(s['properties'])} properties)" for s in bad[:4])
        add(8 - a["Architecture consistency"]["detail"]["pts_screen"], f"Make each screen hold exactly one property, its ViewModel. Violations: {names}{' and more' if len(bad) > 4 else ''}.")
    inj = facts["injection_violations"]
    if inj:
        ex = ", ".join(f"`{i['type']}` takes `{i['dependency']}`" for i in inj[:3])
        add(8 - a["Architecture consistency"]["detail"]["pts_inj"], f"Inject dependencies through a protocol/interface, never a concrete type: {ex}{' and more' if len(inj) > 3 else ''}.")
    if len(facts["di_frameworks"]) > 2:
        add(3, f"Several DI frameworks found ({', '.join(facts['di_frameworks'])}). Pick one per platform so the agent doesn't invent a third way.")
    c = a["Agent context"]
    if c["score"] < c["max"]:
        add(c["max"] - c["score"], "Add a short root CLAUDE.md/AGENTS.md (module map, conventions, commands) and one per module (≤60 lines) that names a reference example to copy. Run this skill's generator to draft them.")
    if build == "fail":
        add(8, "Make the app build from the command line without opening Xcode/Android Studio" + (" (not run yet: run the suggested build command)." if build == "skip" else "."))
    if tests == "fail":
        add(7, "Make the unit tests run and pass from the command line" + (" (not run yet: run the suggested test command)." if tests == "skip" else "."))
    t = a["Domain & ViewModel tests"]
    if t["score"] < t["max"]:
        untested = [x["name"] for x in facts["testable"] if not x["tested"]][:4]
        add(t["max"] - t["score"], "Add unit tests for ViewModels and use cases so the agent can verify its own changes" + (f" (missing: {', '.join('`'+u+'`' for u in untested)})." if untested else "."))
    l = a["Lint & format"]
    if l["score"] < l["max"]:
        add(l["max"] - l["score"], "Configure a linter the agent can run for fast feedback (detekt/ktlint for Kotlin, SwiftLint for Swift).")
    n = a["Naming"]
    if n["score"] < n["max"]:
        add(n["max"] - n["score"], "Use predictable names (`XScreen`, `XViewModel`, `XRepository`/`XRepositoryImpl`, `XUseCase`) so the agent can find and copy the right pattern.")
    fixes.sort(key=lambda x: -x[0])
    return [{"points": p, "fix": t} for p, t in fixes[:5]]


# ---------------------------------------------------------------- main

def scan(root, build="skip", tests="skip"):
    root = Path(root).resolve()
    detect = detect_stack(root)
    modules = {}
    deps = {}
    if detect["gradle"]:
        g = gradle_modules(root)
        modules.update(g)
        for n, m in g.items():
            deps[n] = gradle_deps(m)
    s_mods = swift_modules(root, detect)
    modules.update(s_mods)
    for n, m in s_mods.items():
        deps[n] = swift_deps(m, set(s_mods))

    mod_list = []
    for n, m in modules.items():
        layer = classify_layer(n if m["kind"] != "xcode-app" else "app")
        mod_list.append({"name": n, "path": rel(root, m["path"]), "kind": m["kind"], "layer": layer,
                         "depends_on": sorted(d for d in deps.get(n, set()) if d in modules),
                         "is_root": Path(m["path"]).resolve() == root})
    by_name = {m["name"]: m for m in mod_list}

    violations = []
    for m in mod_list:
        for d in m["depends_on"]:
            tl = by_name[d]["layer"]
            if tl in FORBIDDEN_DEPS.get(m["layer"], set()):
                violations.append({"from": m["name"], "to": d, "from_layer": m["layer"], "to_layer": tl})
            elif m["layer"] == "feature" and tl == "feature":
                violations.append({"from": m["name"], "to": d, "from_layer": "feature", "to_layer": "feature"})

    folder_layers = set()
    for dirpath, dirnames, _ in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for d in dirnames:
            if d.lower() in ("domain", "data"):
                folder_layers.add(d.lower())

    abstract, concrete = collect_types(root)
    known = abstract | concrete
    ki, kc = kotlin_injection_violations(root, concrete, known)
    si, sc = swift_injection_violations(root, concrete, known)
    inj, inj_checked = ki + si, kc + sc
    screens = kotlin_screens(root) + swift_screens(root)
    tfiles = test_files(root)
    test_text = "\n".join(read(f) for f in tfiles)
    test_stems = [f.stem for f in tfiles]
    testable = []
    seen = set()
    for t in viewmodels_and_usecases(root):
        if t["name"] in seen:
            continue
        seen.add(t["name"])
        tested = any(st.startswith(t["name"]) for st in test_stems) or bool(re.search(r"\b" + re.escape(t["name"]) + r"\b", test_text))
        testable.append({**t, "tested": tested})
    total, naming_issues = view_naming(root)

    facts = {
        "repo": str(root),
        "stack": detect,
        "modules": mod_list,
        "layer_violations": violations,
        "folder_layers": folder_layers,
        "kmp": kmp_checks(root) if "kmp" in detect["platforms"] else {"domain_platform_imports": [], "expect_in_wrong_layer": []},
        "screens": screens,
        "injection_violations": inj,
        "injection_checked": inj_checked,
        "package_layering": package_layering(root),
        "feature_folders": feature_folders(root),
        "di_frameworks": di_frameworks(root),
        "context": context_files(root, modules),
        "context_focus": dict(zip(("modules", "ranked_by"), most_changed_modules(root, modules))),
        "testable": testable,
        "lint": lint_config(root, detect["platforms"]),
        "naming": {"total": total, "issues": naming_issues},
        "commands": suggested_commands(root, detect, modules),
        "ios_interop": ios_interop(root) if "kmp" in detect["platforms"] else [],
        "sensitive_areas": sensitive_areas(root, modules),
    }
    areas = score(facts, build, tests)
    facts["folder_layers"] = sorted(folder_layers)
    total_score = sum(a["score"] for a in areas)
    score_max = sum(a["max"] for a in areas)
    return {"score": total_score, "score_max": score_max, "provisional": score_max < 100, "areas": areas, "top_fixes": top_fixes(facts, areas, build, tests), "facts": facts}


def render_md(r):
    f = r["facts"]
    L = []
    pct = round(100 * r["score"] / r["score_max"]) if r["score_max"] else 0
    band = "agent-ready" if pct >= 80 else "workable" if pct >= 60 else "risky" if pct >= 40 else "not ready"
    if r["provisional"]:
        skipped = next(a for a in r["areas"] if a["area"].startswith("Build"))["skipped"]
        L.append(f"# AI readiness: {r['score']}/{r['score_max']} (provisional, {pct}%: {band})\n")
        L.append(f"_{' and '.join(skipped).capitalize()} not run, so {100 - r['score_max']} points are left out of the total. Run them to get the final score out of 100._\n")
    else:
        L.append(f"# AI readiness: {r['score']}/100 ({band})\n")
    L.append(f"Stack: {', '.join(f['stack']['platforms']) or 'not detected'} · Modules: {len(f['modules'])} · DI: {', '.join(f['di_frameworks']) or 'manual / none detected'}\n")
    L.append("| Area | Score |\n|---|---|")
    for a in r["areas"]:
        if a.get("skipped") and a["max"] == 0:
            L.append(f"| {a['area']} | not run |")
        else:
            L.append(f"| {a['area']} | {a['score']}/{a['max']}{' (partly not run)' if a.get('skipped') else ''} |")
    L.append("\n## Top fixes\n")
    for i, x in enumerate(r["top_fixes"], 1):
        L.append(f"{i}. **+{x['points']} pts:** {x['fix']}")
    if f["layer_violations"]:
        L.append("\n## Layer violations\n")
        for v in f["layer_violations"]:
            L.append(f"- `{v['from']}` ({v['from_layer']}) → `{v['to']}` ({v['to_layer']})")
    bad = [s for s in f["screens"] if not s["compliant"]]
    if bad:
        L.append("\n## Screens not following the one-ViewModel rule\n")
        for s in bad:
            L.append(f"- `{s['name']}` in `{s['file']}`: {', '.join(s['properties']) or 'no ViewModel'}")
    if f["injection_violations"]:
        L.append("\n## Concrete types injected (should be a protocol/interface)\n")
        for i in f["injection_violations"]:
            L.append(f"- `{i['type']}` → `{i['dependency']}` in `{i['file']}`")
    if f.get("sensitive_areas"):
        L.append("\n## Areas that should always get human review\n")
        L.append("Auth, payments and user data. AI review alone isn't enough here:\n")
        for x in f["sensitive_areas"]:
            L.append(f"- `{x}`")
    if "kmp" in f["stack"]["platforms"]:
        L.append(f"\nKMP iOS interop: {', '.join(f['ios_interop']) or 'none detected (plain Obj-C headers)'}")
    L.append("\n## Commands for the build & test check\n")
    for k in ("build", "test"):
        for c in f["commands"][k]:
            L.append(f"- {k}: `{c}`")
    L.append("\n---\n*Generated by [mobile-ai-readiness](https://www.aetherius-solutions.com/ai-readiness?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet), "
             "a free tool by Aleksa Simic at [Aetherius](https://www.aetherius-solutions.com/?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet).*\n\n"
             "**Want help closing these gaps?** [Book a free 20-minute review of this report]"
             "(https://www.aetherius-solutions.com/ai-readiness?utm_source=mobile-ai-readiness&utm_medium=report&utm_campaign=lead-magnet#review).")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--build", choices=["pass", "fail", "skip"], default="skip")
    ap.add_argument("--tests", choices=["pass", "fail", "skip"], default="skip")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if not Path(a.repo).is_dir():
        sys.exit(f"Not a directory: {a.repo}")
    r = scan(a.repo, a.build, a.tests)
    out = Path(a.out or a.repo)
    out.mkdir(parents=True, exist_ok=True)
    (out / "ai-readiness.json").write_text(json.dumps(r, indent=2, default=str))
    (out / "ai-readiness.md").write_text(render_md(r))
    print(render_md(r))


if __name__ == "__main__":
    main()
