# AgentLLM - Plugin Architecture

This is the main repository for the AgentLLM project, organized as a multi-repository architecture using git submodules. The monolithic AgentLLM has been split into four separate, focused repositories that work together through a plugin discovery system.

## Repository Structure

This repository serves as the umbrella project and contains the following submodules:

### 1. **agentllm-core**
[https://github.com/durandom/agentllm-core](https://github.com/durandom/agentllm-core)

The core framework that provides:
- Base agent abstractions and interfaces
- AgentRegistry for plugin discovery
- Plugin management via Python entry points
- Common utilities and shared functionality
- pip-installable package: `pip install agentllm-core`

**Purpose**: Provides the foundational framework that all other components build upon.

### 2. **agentllm-agents-rhdh**
[https://github.com/durandom/agentllm-agents-rhdh](https://github.com/durandom/agentllm-agents-rhdh)

Production agents for Red Hat Developer Hub (RHDH):
- ReleaseManager agent
- RHDH-specific toolkits and utilities
- Production-ready agent implementations
- Independent deployment capability

**Purpose**: Contains specialized agents for RHDH integration and workflows.

### 3. **agentllm-agents-demo**
[https://github.com/durandom/agentllm-agents-demo](https://github.com/durandom/agentllm-agents-demo)

Example and demonstration agents:
- DemoAgent implementation
- Sample agent templates
- Educational examples
- Reference implementations

**Purpose**: Provides examples and starting points for building new agents.

### 4. **agentllm-deploy**
[https://github.com/durandom/agentllm-deploy](https://github.com/durandom/agentllm-deploy)

Deployment configurations and infrastructure:
- Multi-stage Containerfile (Docker/Podman compatible)
- Kubernetes manifests
- docker-compose configurations
- Deployment documentation

**Purpose**: Centralized deployment configurations for all components.

## How They Work Together

### Plugin Discovery System

The architecture uses Python entry points for automatic plugin discovery:

1. **agentllm-core** defines the plugin interface and registry
2. Agent repositories (like **agentllm-agents-rhdh** and **agentllm-agents-demo**) register their agents via entry points in `pyproject.toml`
3. At runtime, the AgentRegistry automatically discovers and loads all registered plugins
4. No hard-coded imports or manual registration needed

### Example Entry Point Registration

```toml
[project.entry-points."agentllm.agents"]
release_manager = "agentllm_agents_rhdh.release_manager:ReleaseManager"
```

### Deployment Flow

```
┌─────────────────┐
│  agentllm-core  │  ← Core framework (base layer)
└────────┬────────┘
         │
         ├─────────────────────┐
         │                     │
┌────────▼────────┐   ┌───────▼──────────┐
│ agentllm-agents │   │ agentllm-agents  │  ← Plugin agents
│      -rhdh      │   │     -demo        │
└────────┬────────┘   └───────┬──────────┘
         │                    │
         └──────────┬─────────┘
                    │
         ┌──────────▼──────────┐
         │  agentllm-deploy    │  ← Deployment configs
         └─────────────────────┘
```

## Getting Started

### Clone with Submodules

When cloning this repository, use the `--recursive` flag to initialize all submodules:

```bash
git clone --recursive https://github.com/durandom/agentllm.git
cd agentllm
```

If you already cloned without `--recursive`, initialize submodules with:

```bash
git submodule update --init --recursive
```

### Development Setup

Each submodule can be developed independently:

```bash
# Work on core framework
cd agentllm-core
pip install -e .

# Work on RHDH agents
cd ../agentllm-agents-rhdh
pip install -e .

# Work on demo agents
cd ../agentllm-agents-demo
pip install -e .
```

### Running All Components

For a complete deployment with all agents:

```bash
cd agentllm-deploy
docker build -t agentllm:latest .
docker run agentllm:latest
```

## Development Workflow

### Working on a Submodule

1. Navigate to the submodule directory
2. Create a feature branch
3. Make your changes
4. Commit and push to the submodule's repository

```bash
cd agentllm-core
git checkout -b feature/new-capability
# Make changes
git add .
git commit -m "Add new capability"
git push origin feature/new-capability
```

### Updating Submodules

To pull latest changes from all submodules:

```bash
git submodule update --remote --merge
```

To update a specific submodule:

```bash
cd agentllm-core
git pull origin main
cd ..
git add agentllm-core
git commit -m "Update agentllm-core to latest"
```

### Creating a New Agent Plugin

1. Create a new repository (or use an existing agent repository)
2. Add `agentllm-core` as a dependency
3. Implement your agent class
4. Register it via entry points in `pyproject.toml`
5. Add as a submodule if part of the main project

## Repository Management

### Adding New Repositories

To add a new repository as a submodule:

```bash
git submodule add https://github.com/durandom/new-repo.git new-repo
git commit -m "Add new-repo submodule"
```

### First-Time GitHub Push

Before pushing to GitHub for the first time, you need to:

1. Create the repositories on GitHub:
   - durandom/agentllm
   - durandom/agentllm-core
   - durandom/agentllm-agents-rhdh
   - durandom/agentllm-agents-demo
   - durandom/agentllm-deploy

2. Push each submodule first:
   ```bash
   cd agentllm-core
   git push -u origin main

   cd ../agentllm-agents-rhdh
   git push -u origin main

   cd ../agentllm-agents-demo
   git push -u origin main

   cd ../agentllm-deploy
   git push -u origin main
   ```

3. Then push the main repository:
   ```bash
   cd ..
   git remote add origin https://github.com/durandom/agentllm.git
   git push -u origin main
   ```

## Migration Notes

This repository structure was created from a monolithic AgentLLM repository using an automated migration process. The migration:

- Extracted each component into its own repository with full git history
- Set up proper Python packaging with `pyproject.toml`
- Configured entry points for plugin discovery
- Created deployment configurations
- Established the submodule architecture

The migration artifacts are temporarily kept in `agentllm-migration/` (excluded from git) for reference.

## Benefits of This Architecture

1. **Modularity**: Each component can be developed, tested, and deployed independently
2. **Scalability**: New agents can be added without modifying core code
3. **Versioning**: Each component has independent semantic versioning
4. **Flexibility**: Mix and match agents based on deployment needs
5. **Plugin System**: Automatic discovery via entry points eliminates manual wiring
6. **Clean Dependencies**: Clear separation of concerns and dependencies

## Contributing

When contributing to any submodule:

1. Make changes in the appropriate submodule directory
2. Follow the submodule's contribution guidelines
3. Test your changes within the full system context
4. Update this main repository to reference new submodule commits if needed

## License

Each submodule may have its own license. Please refer to individual repositories for licensing information.

## Support

For issues specific to:
- Core framework: Open issues in agentllm-core repository
- RHDH agents: Open issues in agentllm-agents-rhdh repository
- Demo agents: Open issues in agentllm-agents-demo repository
- Deployment: Open issues in agentllm-deploy repository
- Overall architecture: Open issues in this repository
