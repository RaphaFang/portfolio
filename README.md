# portfolio

Two sites on one server, each in its own folder with its own container.

| Path | What it holds |
| --- | --- |
| [`siyu/`](siyu/README.md) | Si-Yu's portfolio, https://siyu.all-at-once.here |
| [`wu/`](wu/README.md) | Lexi Wu's portfolio, https://wu.all-at-once.here |
| `docker-compose.yml` | Shared: which containers run |
| `Caddyfile` | Shared: which name goes to which container |
| `.github/workflows/deploy.yml`, `scripts/deploy.sh` | Shared: test, then put online |

## Working together

- Work in your own folder. A change to a shared file can stop both sites, so tell the other person first.
- Branches start with a name and say what they do: `siyu/...` or `yyw/...`. Keep them short, and merge them into `main` with a pull request.
- A merge to `main` puts both sites online.

## Put it online

The server needs only Git and Docker. It reads this private repository with a deploy key that cannot write. Packages are installed inside the image, not on the server.

1. Nothing else may use ports 80 and 443 on the server.
2. On the server, make a key with `ssh-keygen -t ed25519` and add the `.pub` file under Settings, Deploy keys, without write access.
3. `git clone git@github.com:si-yu-fang/portfolio.git ~/project/portfolio`, then in that folder `docker compose up -d --build`. The site now runs, but only inside the server. To look at it from your own computer: `ssh -L 8080:localhost:8000 admin@SERVER`, then open http://localhost:8080.
4. In Cloudflare, add A records for `@`, `www`, `siyu` and `wu` with the server's IP address, set to DNS only. Browsers open `.here` addresses with HTTPS only, so the site does not open by name before step 5.
5. `docker compose --profile web up -d --build` also starts Caddy, which gets the HTTPS certificate by itself.

### A second site on the same server

Each site has its own name, for example `wu.all-at-once.here`. It needs a folder with a `Dockerfile`, an A record in Cloudflare (DNS only), a service in `docker-compose.yml` with `build: ./wu` and its own `mem_limit`, and a block in the `Caddyfile`:

```
wu.all-at-once.here {
	reverse_proxy wu:8000
}
```

`wu` is the name of the service, and `8000` is the port its program listens on inside its own container. Two containers can both use 8000. The service needs no `ports:`, because Caddy reaches it inside Docker. Add the block only when the A record exists.

### Updates

GitHub does this by itself (`.github/workflows/deploy.yml`). Every pull request is tested. After a merge to `main` the tests run again, and if they pass, GitHub logs in to the server and runs `scripts/deploy.sh`. Changes in `.md` files alone do not start it. Results are under Actions on GitHub, where Run workflow also starts it by hand.

The login uses its own key. The private part is the repository secret `DEPLOY_KEY`. The public part is one line in `~/.ssh/authorized_keys` on the server, which lets the key do nothing but update the site:

```
restrict,command="cd ~/project/portfolio && git pull --ff-only && exec bash scripts/deploy.sh" ssh-ed25519 AAAA...
```

To do the same by hand, on the server in `~/project/portfolio`: `git pull && bash scripts/deploy.sh`. To go back to an older version, revert the pull request on GitHub and merge that.
