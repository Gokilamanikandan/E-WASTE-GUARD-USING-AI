#!/usr/bin/env python3
"""
run.py — convenience entry point to start the E-WasteGuard AI backend
(and statically-served frontend) with uvicorn.

Usage:
    python run.py
    python run.py --port 8080 --reload
"""
import argparse

import uvicorn


def main():
    parser = argparse.ArgumentParser(description="Run the E-WasteGuard AI server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    args = parser.parse_args()

    print(f"Starting E-WasteGuard AI on http://{args.host}:{args.port}")
    print(f"Swagger docs available at http://{args.host}:{args.port}/docs")

    uvicorn.run("backend.main:app", host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
