.DEFAULT_GOAL := help
COMPOSE := docker compose

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

init: ## Generate .env with random secrets (once)
	@sh scripts/init-env.sh

up: init ## Start the whole stack (ES -> Kibana -> Logstash -> Filebeat)
	$(COMPOSE) up -d --build --wait elasticsearch kibana logstash apache filebeat
	$(COMPOSE) up kibana-setup

ps: ## Show services and health
	$(COMPOSE) ps -a

traffic: ## Generate HTTP traffic on Apache (COUNT=200 DELAY=0.3)
	$(COMPOSE) --profile traffic run --rm traffic

test-pipeline: ## Validate the Logstash pipeline syntax (lab: stop service, then logstash -t)
	$(COMPOSE) stop logstash
	$(COMPOSE) run --rm --no-deps logstash \
	  logstash --path.data /tmp/ls-test -f /usr/share/logstash/pipeline/apache.conf --config.test_and_exit
	$(COMPOSE) start logstash

debug-pipeline: ## Run Logstash in the foreground with rubydebug output (Ctrl+C to stop)
	$(COMPOSE) stop logstash
	$(COMPOSE) run --rm --no-deps -e LOGSTASH_DEBUG=true logstash
	$(COMPOSE) start logstash

verify: ## Check cluster, indices and document counts
	@sh scripts/verify.sh

logs: ## Follow logs of all services
	$(COMPOSE) logs -f --tail=50

down: ## Stop the stack (keep data)
	$(COMPOSE) down

clean: ## Stop the stack and DELETE all data volumes
	$(COMPOSE) down -v

.PHONY: help init up ps traffic test-pipeline debug-pipeline verify logs down clean
