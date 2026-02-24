#!/usr/bin/env python3
"""Simple helper to generate a strong random API key.

Usage:
  python scripts/rotate_keys.py
"""
import secrets

print(secrets.token_urlsafe(48))
