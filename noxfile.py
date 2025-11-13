"""Nox sessions for running tests across all AgentLLM submodules."""

import nox

# Define submodules and their configurations
SUBMODULES = {
    "agentllm-core": {
        "path": "agentllm-core",
        "has_tests": True,
        "has_mypy": True,
        "has_ruff": True,
    },
    "agentllm-agents-rhdh": {
        "path": "agentllm-agents-rhdh",
        "has_tests": True,
        "has_mypy": False,
        "has_ruff": False,
    },
    "agentllm-agents-demo": {
        "path": "agentllm-agents-demo",
        "has_tests": False,  # No tests directory yet
        "has_mypy": False,
        "has_ruff": False,
    },
}

# Default Python versions to test against
PYTHON_VERSIONS = ["3.10", "3.11", "3.12", "3.13"]
# Default to Python 3.13 (or use -p flag to specify different version)
DEFAULT_PYTHON = "3.13"


@nox.session(python=DEFAULT_PYTHON, name="tests")
def run_all_tests(session):
    """Run tests for all submodules that have tests."""
    session.log("=" * 60)
    session.log("Running tests across all submodules")
    session.log("=" * 60)

    failed_modules = []

    for name, config in SUBMODULES.items():
        if config["has_tests"]:
            session.log(f"\n{'=' * 60}")
            session.log(f"Testing {name}")
            session.log("=" * 60)

            try:
                session.cd(config["path"])
                # Install dependencies
                session.run("uv", "pip", "install", "-e", ".[dev]", silent=False)
                # Run pytest
                session.run("uv", "run", "pytest", "-v", silent=False)
                session.cd("..")
            except Exception as e:
                session.error(f"Tests failed for {name}: {e}")
                failed_modules.append(name)
                session.cd("..")
        else:
            session.log(f"\nℹ️  Skipping {name} (no tests configured)")

    if failed_modules:
        session.error(f"Tests failed for: {', '.join(failed_modules)}")
    else:
        session.log("\n✅ All tests passed!")


@nox.session(python=DEFAULT_PYTHON, name="test")
@nox.parametrize("module", list(SUBMODULES.keys()), ids=list(SUBMODULES.keys()))
def run_single_test(session, module):
    """Run tests for a specific submodule.

    Usage: nox -s "test(agentllm-core)"
    """
    config = SUBMODULES[module]

    if not config["has_tests"]:
        session.skip(f"{module} has no tests configured")
        return

    session.log(f"Testing {module}")
    session.cd(config["path"])

    # Install dependencies
    session.run("uv", "pip", "install", "-e", ".[dev]", silent=False)

    # Run pytest
    session.run("uv", "run", "pytest", "-v", silent=False)


@nox.session(python=DEFAULT_PYTHON, name="lint")
def lint_all(session):
    """Run linting (ruff) for all submodules that support it."""
    session.log("=" * 60)
    session.log("Running linting across all submodules")
    session.log("=" * 60)

    # Install ruff in the main session
    session.install("ruff")

    failed_modules = []

    for name, config in SUBMODULES.items():
        if config["has_ruff"]:
            session.log(f"\n{'=' * 60}")
            session.log(f"Linting {name}")
            session.log("=" * 60)

            try:
                session.cd(config["path"])
                session.run("ruff", "check", ".", silent=False)
                session.cd("..")
            except Exception as e:
                session.error(f"Linting failed for {name}: {e}")
                failed_modules.append(name)
                session.cd("..")
        else:
            session.log(f"\nℹ️  Skipping {name} (ruff not configured)")

    if failed_modules:
        session.error(f"Linting failed for: {', '.join(failed_modules)}")
    else:
        session.log("\n✅ All linting passed!")


@nox.session(python=DEFAULT_PYTHON, name="format")
def format_all(session):
    """Run code formatting (ruff format) for all submodules."""
    session.log("=" * 60)
    session.log("Formatting code across all submodules")
    session.log("=" * 60)

    # Install ruff in the main session
    session.install("ruff")

    for name, config in SUBMODULES.items():
        if config["has_ruff"]:
            session.log(f"\n{'=' * 60}")
            session.log(f"Formatting {name}")
            session.log("=" * 60)

            session.cd(config["path"])
            session.run("ruff", "format", ".", silent=False)
            session.cd("..")
        else:
            session.log(f"\nℹ️  Skipping {name} (ruff not configured)")


@nox.session(python=DEFAULT_PYTHON, name="typecheck")
def typecheck_all(session):
    """Run type checking (mypy) for all submodules that support it."""
    session.log("=" * 60)
    session.log("Type checking across all submodules")
    session.log("=" * 60)

    failed_modules = []

    for name, config in SUBMODULES.items():
        if config["has_mypy"]:
            session.log(f"\n{'=' * 60}")
            session.log(f"Type checking {name}")
            session.log("=" * 60)

            try:
                session.cd(config["path"])
                # Install with dev dependencies for mypy
                session.run("uv", "pip", "install", "-e", ".[dev]", silent=False)
                session.run("uv", "run", "mypy", "src", silent=False)
                session.cd("..")
            except Exception as e:
                session.error(f"Type checking failed for {name}: {e}")
                failed_modules.append(name)
                session.cd("..")
        else:
            session.log(f"\nℹ️  Skipping {name} (mypy not configured)")

    if failed_modules:
        session.error(f"Type checking failed for: {', '.join(failed_modules)}")
    else:
        session.log("\n✅ All type checks passed!")


@nox.session(python=DEFAULT_PYTHON, name="ci")
def ci(session):
    """Run all CI checks (tests + lint + typecheck)."""
    session.log("=" * 60)
    session.log("Running full CI suite")
    session.log("=" * 60)

    # Run tests
    session.log("\n" + "=" * 60)
    session.log("PHASE 1: Tests")
    session.log("=" * 60)
    session.notify("tests")

    # Run linting
    session.log("\n" + "=" * 60)
    session.log("PHASE 2: Linting")
    session.log("=" * 60)
    session.notify("lint")

    # Run type checking
    session.log("\n" + "=" * 60)
    session.log("PHASE 3: Type Checking")
    session.log("=" * 60)
    session.notify("typecheck")


@nox.session(python=PYTHON_VERSIONS, name="test-matrix")
def test_matrix(session):
    """Run tests across multiple Python versions."""
    session.log(f"Running tests with Python {session.python}")

    for name, config in SUBMODULES.items():
        if config["has_tests"]:
            session.log(f"\nTesting {name} with Python {session.python}")
            session.cd(config["path"])

            try:
                session.run("uv", "pip", "install", "-e", ".[dev]", silent=True)
                session.run("uv", "run", "pytest", "-v", silent=False)
                session.cd("..")
            except Exception as e:
                session.error(f"Tests failed for {name} with Python {session.python}: {e}")
                session.cd("..")


@nox.session(python=DEFAULT_PYTHON, name="install-all")
def install_all(session):
    """Install all submodules in development mode."""
    session.log("=" * 60)
    session.log("Installing all submodules in development mode")
    session.log("=" * 60)

    for name, config in SUBMODULES.items():
        session.log(f"\nInstalling {name}")
        session.cd(config["path"])
        session.run("uv", "pip", "install", "-e", ".[dev]", silent=False)
        session.cd("..")

    session.log("\n✅ All submodules installed!")


@nox.session(python=DEFAULT_PYTHON, name="proxy", venv_backend="none")
def proxy(session):
    """Start LiteLLM proxy with AgentLLM agents on port 8890.

    Available agents:
    - agno/demo-agent: Demo agent with favorite color configuration
    - agno/release-manager: Release management assistant

    Usage: nox -s proxy
    """
    session.log("=" * 60)
    session.log("Starting LiteLLM Proxy with AgentLLM agents")
    session.log("=" * 60)
    session.log("\nℹ️  Available agents:")
    session.log("  • agno/demo-agent (simple demo with color tools)")
    session.log("  • agno/release-manager (RHDH release management)")

    # Sync workspace dependencies (skip root, explicitly install workspace members)
    session.log("\n📦 Syncing workspace dependencies...\n")
    # First sync to create venv and install dependencies
    session.run("uv", "sync", "--no-install-project", external=True)
    # Then explicitly install workspace members in editable mode
    session.run("uv", "pip", "install", "-e", "agentllm-core", "-e", "agentllm-agents-rhdh", "-e", "agentllm-agents-demo", external=True)

    session.log("\n🚀 Starting proxy on port 8890...\n")
    session.run(
        "uv", "run",
        "litellm",
        "--config", "agentllm-deploy/proxy_config.yaml",
        "--port", "8890",
        "--detailed_debug",
        external=True
    )


@nox.session(python=DEFAULT_PYTHON, name="hello", venv_backend="none")
def hello(session):
    """Test the running proxy with a series of requests.

    Prerequisites: Proxy must be running (nox -s proxy)

    Usage: nox -s hello
    """
    import json
    import subprocess

    print("\n🚀 Testing AgentLLM Proxy...\n")

    # Check if proxy is running
    print("1️⃣  Checking if proxy is running on port 8890...")
    result = subprocess.run(["lsof", "-i:8890"], capture_output=True, text=True)

    if result.returncode != 0:
        print("❌ Proxy is not running!")
        print("\n💡 Start the proxy first:")
        print("   nox -s proxy")
        print("\nOr run in background:")
        print("   nox -s proxy &")
        return

    print("✅ Proxy is running!\n")

    # Test 1: Health check (readiness - lightweight, doesn't test models)
    print("2️⃣  Testing /health/readiness endpoint...")
    result = subprocess.run(["curl", "-s", "http://localhost:8890/health/readiness"], capture_output=True, text=True)
    try:
        data = json.loads(result.stdout)
        if data.get("status") == "healthy":
            print("   ✅ Proxy is healthy and ready\n")
        else:
            print(f"   Response: {result.stdout}\n")
    except Exception:
        print(f"   Response: {result.stdout}\n")

    # Test 2: List models
    print("3️⃣  Testing /v1/models endpoint...")
    result = subprocess.run(
        [
            "curl",
            "-s",
            "http://localhost:8890/v1/models",
            "-H",
            "Authorization: Bearer sk-agno-test-key-12345",
        ],
        capture_output=True,
        text=True,
    )
    try:
        data = json.loads(result.stdout)
        models = [m.get("id") for m in data.get("data", [])]
        print(f"   Available models: {models}\n")
    except Exception:
        print(f"   Response: {result.stdout}\n")

    # Test 3: Hello world chat completion
    print("4️⃣  Testing chat completion with agno/demo-agent...")
    print("   (Note: This will fail without LLM API keys configured)\n")

    result = subprocess.run(
        [
            "curl",
            "-s",
            "http://localhost:8890/v1/chat/completions",
            "-H",
            "Authorization: Bearer sk-agno-test-key-12345",
            "-H",
            "Content-Type: application/json",
            "-d",
            json.dumps(
                {
                    "model": "agno/demo-agent",
                    "messages": [{"role": "user", "content": "Hello from nox! What's your favorite color?"}],
                    "metadata": {
                        "user_id": "test-user-from-nox",
                        "session_id": "test-session-123",
                    }
                }
            ),
        ],
        capture_output=True,
        text=True,
    )

    print("   Request:")
    print('   {"model": "agno/demo-agent", "messages": [...], "metadata": {"user_id": "test-user-from-nox", "session_id": "test-session-123"}}')
    print("\n   Response:")
    try:
        data = json.loads(result.stdout)
        if "error" in data:
            print(f"   ❌ Error: {data['error']}")
            if "message" in data["error"]:
                print(f"      {data['error']['message']}")
            print("\n   💡 Common issues:")
            print("      - Missing GEMINI_API_KEY in environment")
            print("      - Agent not configured properly")
            print("      - Database not initialized")
        elif "choices" in data:
            content = data["choices"][0]["message"]["content"]
            print(f"   ✅ Success! Agent responded:\n")
            print(f"      {content}\n")
        else:
            print(f"   {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"   Raw response: {result.stdout}")
        print(f"   Parse error: {e}")

    print("\n✨ Test complete!\n")


@nox.session(python=DEFAULT_PYTHON, name="verify-deploy")
def verify_deploy(session):
    """Verify deployment configurations."""
    session.log("=" * 60)
    session.log("Verifying deployment configurations")
    session.log("=" * 60)

    deploy_path = "agentllm-deploy"

    # Check that deployment files exist
    files_to_check = [
        f"{deploy_path}/Containerfile",
        f"{deploy_path}/docker-compose.yml",
        f"{deploy_path}/requirements.txt",
    ]

    import os
    for file in files_to_check:
        if os.path.exists(file):
            session.log(f"✓ Found {file}")
        else:
            session.error(f"✗ Missing {file}")

    session.log("\n✅ Deployment configuration verified!")


@nox.session(python=DEFAULT_PYTHON, name="clean")
def clean(session):
    """Clean up build artifacts, cache files, and virtual environments."""
    session.log("=" * 60)
    session.log("Cleaning up artifacts across all submodules")
    session.log("=" * 60)

    import shutil
    import os

    patterns = [
        "**/__pycache__",
        "**/*.pyc",
        "**/*.pyo",
        "**/.pytest_cache",
        "**/.mypy_cache",
        "**/.ruff_cache",
        "**/dist",
        "**/build",
        "**/*.egg-info",
        ".nox",
    ]

    for name, config in SUBMODULES.items():
        session.log(f"\nCleaning {name}")
        base_path = config["path"]

        # Remove cache directories
        for pattern in ["__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
                       "dist", "build", "*.egg-info"]:
            for root, dirs, files in os.walk(base_path):
                for dir_name in dirs:
                    if pattern.replace("*", "") in dir_name:
                        dir_path = os.path.join(root, dir_name)
                        session.log(f"  Removing {dir_path}")
                        shutil.rmtree(dir_path, ignore_errors=True)

    # Clean root .nox directory
    if os.path.exists(".nox"):
        session.log("\nRemoving .nox directory")
        shutil.rmtree(".nox", ignore_errors=True)

    session.log("\n✅ Cleanup complete!")
