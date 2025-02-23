#!/usr/bin/env python

# This is only for educational purposes. No one is responsible for any type of damage.

__author__ = "https://t.me/yelowusername"
__url__ = "https://github.com/JFC-Group/jont-stb-bind"

"""
A Python-based TCP server that emulates the JF/AF ONT authentication response mechanism used by J Set-Top Boxes (STBs).

The server listens on port 54321 and accepts authentication requests containing the STB's RSN (Remote Serial Number) and model number. It generates an HMAC-SHA256 authentication token using the configured key and returns a response containing the emulated ONT model number, router serial number, and Base64-encoded authentication token.

This allows the authentication response mechanism to be reproduced without relying on the original J ONT.

Usage: server.py --model JCOW414 --serial RSXXXXXXX012345 --host 127.0.0.1 --port 54321
"""


import argparse
import base64
import hashlib
import hmac
import socket

DEFAULT_ONT_MODEL = "JCOW414"
DEFAULT_ONT_SERIAL = "RSXXXXXXX012345"

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 54321

DEFAULT_KEY = "BdnVIXawmvMMaW10"


def handle_client(client_socket, args):
  message = client_socket.recv(512).decode().strip()
  print(f"Received message: {message}")

  if not message.startswith("R"):
    response = ""
  else:
    parts = message.split(",")

    if len(parts) != 2:
      response = "INVALID,INVALID,invalid_token"
    else:
      rsn, model = parts

      data = (rsn + model + args.key).encode()
      hmac_result = hmac.new(
        args.key.encode(),
        data,
        hashlib.sha256
      ).digest()

      token = base64.b64encode(hmac_result).decode()

      print("STB Serial:", rsn)
      print("STB Model:", model)
      print("Generated Token:", token)

      response = f"{args.model},{args.serial},{token}"

  print(f"Sending response: {response}")
  client_socket.sendall(response.encode())


def main():
  parser = argparse.ArgumentParser(
    description="J ONT authentication protocol server emulator"
  )

  parser.add_argument("--model", default=DEFAULT_ONT_MODEL,
                      help=f"ONT (Router) model (default: {DEFAULT_ONT_MODEL})")
  parser.add_argument("--serial", default=DEFAULT_ONT_SERIAL,
                      help=f"ONT (Router) serial number (default: {DEFAULT_ONT_SERIAL})")
  parser.add_argument("--host", default=DEFAULT_HOST,
                      help=f"Bind address (default: {DEFAULT_HOST})")
  parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                      help=f"Bind port (default: {DEFAULT_PORT})")
  parser.add_argument("--key", default=DEFAULT_KEY, help="HMAC secret key")

  args = parser.parse_args()

  server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

  try:
    server_socket.bind((args.host, args.port))
    server_socket.listen(10)

    print(f"Server listening on {args.host}:{args.port}")
    print(f"ONT Model: {args.model}")
    print(f"ONT Serial: {args.serial}")

    while True:
      client_socket, addr = server_socket.accept()

      print(f"\nAccepted connection from {addr}")

      with client_socket:
        handle_client(client_socket, args)

  except KeyboardInterrupt:
    print("\nServer terminated.")

  except OSError as e:
    print(f"Server error: {e}")

  finally:
    server_socket.close()
    print("Server socket closed.")


if __name__ == "__main__":
  main()
