-include .env

.PHONY: set-up compose-up compose-down socnet-rebuild

set-up:
	cd socnet-stub && uv sync --group run

compose-up:
	./socnet-stub/.venv/bin/mlx_lm.server --model $(AGENT_MODEL) --port $(AGENT_PORT) > logs/mlx_lm-server.log 2>&1 &
	podman compose up --build -d

compose-down:
	podman compose down -v
	kill $$(lsof -nP -iTCP:$(AGENT_PORT) -sTCP:LISTEN -t)

socnet-rebuild:
	podman stop socnet-stub
	podman rm socnet-stub
	podman compose up --build -d socnet-stub
