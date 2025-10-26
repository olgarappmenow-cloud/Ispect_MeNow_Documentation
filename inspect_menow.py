# inspect_menow.py
import sys, pathlib, inspect, pkgutil, importlib

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

def walk_package(pkg_name):
    pkg = importlib.import_module(pkg_name)
    seen = set()
    print(f"\n=== PACKAGE {pkg_name} @ {getattr(pkg, '__file__', '?')} ===")
    def show_module(mod):
        print(f"\n--- MODULE {mod.__name__} @ {getattr(mod, '__file__', '?')} ---")
        funcs = [(n, f) for n, f in inspect.getmembers(mod, inspect.isfunction)]
        classes = [(n, c) for n, c in inspect.getmembers(mod, inspect.isclass)]
        if funcs:
            print("Functions:")
            for n, f in funcs:
                try:
                    sig = str(inspect.signature(f))
                except Exception:
                    sig = "(...)"
                print(f"  - {n}{sig}")
        if classes:
            print("Classes:")
            for n, c in classes:
                print(f"  - {n}")
                # list public methods
                methods = [(mn, mf) for mn, mf in inspect.getmembers(c, inspect.isfunction)
                           if not mn.startswith('_')]
                for mn, mf in methods:
                    try:
                        sig = str(inspect.signature(mf))
                    except Exception:
                        sig = "(...)"
                    print(f"     · {mn}{sig}")

    show_module(pkg)
    # walk submodules
    if hasattr(pkg, "__path__"):
        for m in pkgutil.walk_packages(pkg.__path__, prefix=pkg.__name__ + "."):
            name = m.name
            if name in seen:
                continue
            seen.add(name)
            try:
                mod = importlib.import_module(name)
            except Exception as e:
                print(f"\n[skip] {name}: import error -> {e}")
                continue
            show_module(mod)

def main():
    for pname in ["menow_chem_descriptors", "menow_chem_pred"]:
        try:
            walk_package(pname)
        except Exception as e:
            print(f"\n[error] {pname}: {e}")

if __name__ == "__main__":
    main()
