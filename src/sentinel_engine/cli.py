"""Sentinel Engine - CLI entry point."""

from __future__ import annotations

import asyncio
import typer
from rich.console import Console
from rich.table import Table

from sentinel_engine.channels import get_registry, SearchResult
from sentinel_engine.adapters.base import AdapterRegistry
from sentinel_engine.config import get_config, Config, PlatformConfig, DEFAULT_CONFIG_PATH

app = typer.Typer(
    name="sentinel-engine",
    help="AI agent internet access toolkit",
    no_args_is_help=True,
)
console = Console()


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output"),
) -> None:
    """Sentinel Engine - Give your AI agent eyes to see the entire internet."""
    if verbose:
        console.print("[dim]Verbose mode enabled[/dim]")


@app.command()
def version() -> None:
    """Show version information."""
    console.print("Sentinel Engine 0.1.0")


@app.command()
def config_show() -> None:
    """Show current configuration."""
    config = get_config()
    table = Table(title="Sentinel Engine Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Cache directory", str(config.cache_dir))
    table.add_row("Log level", config.log_level)
    table.add_row("Timeout (s)", str(config.timeout))
    table.add_row("Max retries", str(config.max_retries))
    
    console.print(table)
    console.print()
    console.print("[bold]Platforms:[/bold]")
    for platform in ["twitter", "reddit", "youtube", "github", "bilibili", "xiaohongshu"]:
        pc = config.get_platform(platform)
        status = "[green]enabled[/green]" if pc.enabled else "[red]disabled[/red]"
        key_status = "set" if pc.api_key else "not set"
        console.print(f"  {platform}: {status}, API key: {key_status}")


@app.command()
def doctor() -> None:
    """Check health of all platform adapters and channels."""
    adapter_registry = AdapterRegistry()
    from sentinel_engine.channels import get_registry as get_channel_registry

    # Use the global registry if set, otherwise the empty one
    global_registry = get_registry()
    if global_registry is not None:
        adapter_registry = global_registry
    
    channel_registry = get_channel_registry()

    console = Console()

    # Check adapter health
    console.print("[bold]Adapter Health Check[/bold]")
    table = Table(title="Platform Adapters")
    table.add_column("Platform", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Active Backend", style="yellow")

    for platform_name in adapter_registry.list_names():
        adapter = adapter_registry.get(platform_name)
        if adapter is not None:
            healthy = adapter.health_check()
            status = "healthy" if healthy else "unhealthy"
            active_backend = adapter.platform_id
        else:
            status = "unknown"
            active_backend = "N/A"
        table.add_row(platform_name, status, active_backend)

    console.print(table)
    console.print()

    # Check channel health
    console.print("[bold]Channel Health Check[/bold]")
    channels = channel_registry.list_all()
    if channels:
        channel_table = Table(title="Channels")
        channel_table.add_column("Channel", style="cyan")
        channel_table.add_column("Platform", style="green")
        channel_table.add_column("Health", style="yellow")
        for channel in channels:
            healthy = channel.health_check()
            status = "healthy" if healthy else "unhealthy"
            channel_table.add_row(
                channel.name,
                channel.platform,
                status,
            )
        console.print(channel_table)
    else:
        console.print("[italic]No channels registered.[/italic]")

    console.print()

    # Overall status
    all_adapter_healthy = all(
        adapter.health_check() for adapter in adapter_registry.get_all()
    )
    all_channel_healthy = all(
        channel.health_check() for channel in channels
    )
    overall = "healthy" if all_adapter_healthy and all_channel_healthy else "issues found"
    console.print(f"[bold overall]{overall}[/bold overall]")


@app.command()
def search(query: str, limit: int = typer.Option(10, "--limit", "-l", help="Maximum results")) -> None:
    """Search across all registered channels."""
    async def _do_search():
        registry = get_registry()
        all_results: list[SearchResult] = []
        platforms_found: list[str] = []
        
        for channel in registry.list_all():
            platform = channel.platform
            platforms_found.append(platform)
            try:
                results = await channel.search(query, limit)
                all_results.extend(results)
            except Exception as e:
                console.print("[red]Error searching {}:[/red] {}".format(platform, e))
        
        # Deduplicate by URL
        seen_urls: set[str] = set()
        unique_results = []
        for r in all_results:
            if r.url not in seen_urls:
                seen_urls.add(r.url)
                unique_results.append(r)
        
        if not unique_results:
            console.print("[yellow]No results found for query: '{}'[/yellow]".format(query))
            return
        
        table = Table(title="Search Results: {}".format(query))
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", style="cyan")
        table.add_column("Platform", style="green")
        table.add_column("URL", style="magenta")
        table.add_column("Snippet", style="white")
        
        for i, r in enumerate(unique_results[:limit], 1):
            snippet = r.snippet[:100] if r.snippet else ""
            table.add_row(str(i), r.title, r.platform, r.url, snippet)
        
        console.print(table)
        n_platforms = len(set(platforms_found))
        console.print("Found {} results across {} platforms".format(len(unique_results), n_platforms))
    
    asyncio.run(_do_search())


app_configure = typer.Typer(help="Configure Sentinel Engine settings")


@app_configure.command()
def platform(
    platform_name: str = typer.Argument(help="Platform name (twitter, reddit, youtube, github, bilibili, xiaohongshu)"),
    key: str = typer.Option(..., "--key", "-k", help="Config key to set (e.g., api_key)"),
    value: str = typer.Option(..., "--value", "-v", help="Value to set"),
) -> None:
    """Set a configuration value for a platform."""
    config = get_config()
    platform_config = config.get_platform(platform_name)
    
    # Set the key on the platform config
    if hasattr(platform_config, key):
        setattr(platform_config, key, value)
    else:
        # Allow extra keys
        platform_config.extra[key] = value
    
    # Save the config
    config.save(DEFAULT_CONFIG_PATH)
    typer.echo(f"Set {platform_name}.{key} = '{value}' and saved to {DEFAULT_CONFIG_PATH}")


@app_configure.command()
def general(
    key: str = typer.Option(..., "--key", "-k", help="Config key to set"),
    value: str = typer.Option(..., "--value", "-v", help="Value to set"),
) -> None:
    """Set a general configuration key."""
    config = get_config()
    
    # Set the key on the config
    if hasattr(config, key):
        setattr(config, key, value)
    else:
        # Allow extra keys via model_dump
        config.extra[key] = value
    
    # Save the config
    config.save(DEFAULT_CONFIG_PATH)
    typer.echo(f"Set general.{key} = '{value}' and saved to {DEFAULT_CONFIG_PATH}")


def setup_configure(app: typer.Typer) -> None:
    """Register the configure subcommands with the main app."""
    app.add_typer(app_configure, name="configure", help="Configure Sentinel Engine settings")


setup_configure(app)

@app_configure.command()
def env() -> None:
    """Export configuration as environment variable statements."""
    from pathlib import Path
    from sentinel_engine.config import get_config
    from rich.console import Console
    
    config = get_config()
    console = Console()
    
    # Get all config values
    data = config.model_dump(exclude_defaults=True, exclude_none=True)
    
    def to_env_name(key: str) -> str:
        """Convert a config key to an environment variable name."""
        parts = key.split(".")
        if len(parts) > 1:
            return "SENTINEL_" + "__".join(p.upper() for p in parts)
        else:
            return "SENTINEL_" + key.upper()
    
    def format_value(value: Any) -> str:
        """Format a value for export statement."""
        if isinstance(value, bool):
            return str(value).lower()
        elif isinstance(value, (int, float)):
            return str(value)
        elif isinstance(value, str):
            escaped = value.replace("'", "'\\\\''")
            return escaped
        elif isinstance(value, Path):
            return str(value)
        else:
            return str(value)
    
    # Process each top-level field
    for key, value in data.items():
        env_name = to_env_name(key)
        formatted = format_value(value)
        console.print(f"export {env_name}={formatted}")
