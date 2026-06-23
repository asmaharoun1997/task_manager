# Raccourcis pratiques. Usage : make up / make down / make logs / make test

.PHONY: up down logs ps test clean

up:        ## Démarre toute la stack en arrière-plan
	docker compose up -d --build

down:      ## Arrête la stack
	docker compose down

logs:      ## Affiche les logs en continu
	docker compose logs -f

ps:        ## État des conteneurs
	docker compose ps

test:      ## Lance les tests dans le conteneur api
	docker compose run --rm api pytest -q

clean:     ## Arrête tout et supprime les volumes (efface la base !)
	docker compose down -v
