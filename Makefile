.DEFAULT_GOAL := help
.PHONY: help check-server info check bootstrap verify plan apply syntax init

# если передали PASS=1 — добавим флаг -k (спросить SSH-пароль), иначе — ''
SSH_PASS = $(if $(PASS),-k)

help:
	@echo "make init"
	@echo "make info      SERVER=name [PASS=1]"
	@echo "make check     SERVER=name [PASS=1]"
	@echo "make bootstrap SERVER=name [PASS=1]"
	@echo "make verify    SERVER=name [PASS=1]"
	@echo "make plan      SERVER=name [PASS=1]"
	@echo "make apply     SERVER=name [PASS=1]"
	@echo "make syntax"

check-server:
	@test -f "inventory/$(SERVER).yml" || { echo "Server '$(SERVER)' not found"; exit 1; }

info: check-server
	ansible-playbook playbooks/info.yml -i inventory/$(SERVER).yml $(SSH_PASS)

check: check-server
	ansible-playbook playbooks/check.yml -i inventory/$(SERVER).yml $(SSH_PASS)

bootstrap: check-server
	ansible-playbook playbooks/bootstrap.yml -i inventory/$(SERVER).yml $(SSH_PASS)

verify: check-server
	ansible-playbook playbooks/verify.yml -i inventory/$(SERVER).yml -K $(SSH_PASS)

plan: check-server
	ansible-playbook playbooks/setup.yml -i inventory/$(SERVER).yml -K --check $(SSH_PASS)

apply: check-server
	ansible-playbook playbooks/setup.yml -i inventory/$(SERVER).yml -K $(SSH_PASS)

syntax:
	@set -e; for file in playbooks/*.yml; do \
		ansible-playbook "$$file" -i inventory/example.yml --syntax-check; \
	done

init:
	python3 scripts/init.py