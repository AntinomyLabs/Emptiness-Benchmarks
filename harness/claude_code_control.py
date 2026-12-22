"""Claude Code as Harbor runs it, with what Emptiness has: an answer may be as long, and on the gateway the requests of one
task go where its cache is."""

from harbor.agents.installed.claude_code import ClaudeCode


class Control(ClaudeCode):
    def _resolve_auth_env(self):
        env = super()._resolve_auth_env() | {"CLAUDE_CODE_MAX_OUTPUT_TOKENS": "128000"}
        if self.model_name.startswith("deepseek/"):
            env["ANTHROPIC_CUSTOM_HEADERS"] = f"x-session-affinity: {self.logs_dir.parent.name}"
        return env
