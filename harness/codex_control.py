"""Codex CLI as Harbor runs it, with the model of Emptiness: over the same gateway, which has an address for Codex, at the
same effort, and with the requests of one task going where its cache is."""

from pathlib import Path

from harbor.agents.installed.codex import Codex

CATALOG = "codex_models.json"  # the gateway's own entry for the model, and the effort `max`, which it leaves out


class Control(Codex):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._base_config = {
            "model_provider": "vercel",
            "model_catalog_json": (self._REMOTE_CODEX_HOME / CATALOG).as_posix(),
            "model_providers": {
                "vercel": {
                    "name": "Vercel AI Gateway",
                    "base_url": "https://ai-gateway.vercel.sh/codex/v1",
                    "env_key": "OPENAI_API_KEY",
                    "wire_api": "responses",
                    "http_headers": {"x-session-affinity": self.logs_dir.parent.name},
                }
            },
        }

    async def _upload_effective_config(self, environment, config, remote_path):
        await self._upload_config_text(
            environment,
            content=(Path(__file__).parent / CATALOG).read_text(),
            remote_path=(self._REMOTE_CODEX_HOME / CATALOG).as_posix(),
            filename=CATALOG,
        )
        await super()._upload_effective_config(environment, config, remote_path)
