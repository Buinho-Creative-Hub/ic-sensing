# manage.py — CLI de gestão do IC Sensing (sem painel web nesta v0.1;
# quando houver back-office, aplicar patterns/auth-backend.md do buinho-os).
#
# Uso:
#   python manage.py add-room "Sala de Exposição" --slug expo --floor "Piso 0"
#   python manage.py list-rooms

import argparse
import re
import secrets
import unicodedata

import db


def slugify(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    ap = argparse.ArgumentParser(description="Gestão de salas do IC Sensing")
    sub = ap.add_subparsers(dest="cmd", required=True)

    add = sub.add_parser("add-room", help="registar sala nova (gera token do nó)")
    add.add_argument("name")
    add.add_argument("--slug", default=None)
    add.add_argument("--floor", default="")

    sub.add_parser("list-rooms", help="listar salas e tokens")

    args = ap.parse_args()

    if args.cmd == "add-room":
        token = secrets.token_hex(16)
        slug = args.slug or slugify(args.name)
        db.add_room(args.name, slug, args.floor, token)
        print(f"Sala criada: {args.name} (slug: {slug})")
        print(f"Token do nó ESP-12 (colar no firmware): {token}")
    elif args.cmd == "list-rooms":
        con = db.get_db()
        for r in con.execute("SELECT * FROM rooms ORDER BY name"):
            print(f"{r['slug']:20s} {r['name']:35s} {r['floor']:12s} token={r['token']}")
        con.close()


if __name__ == "__main__":
    main()
