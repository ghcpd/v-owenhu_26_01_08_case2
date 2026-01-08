import sys
import importlib.machinery
import importlib.util
import traceback


def load_module_from_path(path, name):
    loader = importlib.machinery.SourceFileLoader(name, path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def run_tests(path):
    try:
        module = load_module_from_path(path, 'target_module')
    except Exception as e:
        print(f"ERROR importing {path}: {e}")
        traceback.print_exc()
        return 2

    # Basic smoke tests that should work on both original and hardened files
    try:
        sm = module.SessionManager()
        sid = sm.create_session('testuser')
        assert isinstance(sid, str) and sid in sm.sessions

        client = module.APIClient()
        out = client.make_request('/ping', {'a': 1})
        assert '/ping' in out

    except AssertionError as e:
        print("TEST ASSERTION FAILED:", e)
        traceback.print_exc()
        return 1
    except Exception as e:
        print("TEST ERROR:", e)
        traceback.print_exc()
        return 3

    print("SMOKE TESTS PASSED for", path)
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: run_tests_for_file.py <path-to-file>")
        sys.exit(4)
    path = sys.argv[1]
    code = run_tests(path)
    sys.exit(code)
