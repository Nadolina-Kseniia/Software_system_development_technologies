# Развертывание и откат

## Развертывание
1. Убедитесь, что вы находитесь на сервере с установленным Docker и Compose.
2. Склонируйте репозиторий или скачайте `compose.prod.yaml`.
3. Выполните команду:
   `docker compose -f compose.prod.yaml up -d`

## Откат (Rollback)
Если новая версия (тег `latest`) содержит ошибки, откатитесь на предыдущую стабильную версию.
1. Узнайте SHA-хеш предыдущего коммита: `git log --oneline -5`.
2. В файле `compose.prod.yaml` измените тег `latest` на `sha-<короткий_хеш>`.
3. Выполните:
   `docker compose -f compose.prod.yaml pull`
   `docker compose -f compose.prod.yaml up -d`
