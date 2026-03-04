
import click

from qapilot.utils.config import get_settings


@click.command()
def init() -> None:
    get_settings()
    click.echo("OK click")


def _main() -> None:
    try:
        init(standalone_mode=False)
    except Exception as e:
        click.echo(str(e), err=True)
        raise SystemExit(1) from e


if __name__ == "__main__":
    _main()

