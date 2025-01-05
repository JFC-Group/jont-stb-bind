#!/usr/bin/env python

# This is only for educational purposes. No one is responsible for any type of damage.

__author__ = "itsyourap"
__url__ = "https://github.com/JFC-Group/jont-stb-bind"

"""
A Python TCP client designed to communicate with the J ONT authentication server.

The client accepts an STB's RSN and model number as input, constructs an authentication request, and sends it to the server over TCP. It receives and parses the server's response, extracting the ONT model number, router serial number, and generated authentication token.

This client is primarily intended for testing and validating the request-response protocol independently of the physical J ONT.

Usage: client.py --rsn RSXXXXXXX012345 --model JHSD100 --host 192.168.29.1 --port 54321
"""


import socket
import argparse

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 54321


def main():
  parser = argparse.ArgumentParser(
    description="J STB authentication protocol client"
  )

  parser.add_argument("--rsn", required=True, help="STB RSN")
  parser.add_argument("--model", required=True, help="STB model number")
  parser.add_argument("--host", default=DEFAULT_HOST,
                      help=f"Server address (default: {DEFAULT_HOST})")
  parser.add_argument("--port", type=int, default=DEFAULT_PORT,
                      help=f"Server port (default: {DEFAULT_PORT})")

  args = parser.parse_args()

  message = f"{args.rsn},{args.model}"

  try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
      client.settimeout(10)
      client.connect((args.host, args.port))
      client.sendall(message.encode())

      response = client.recv(512).decode().strip()

    print(f"\nServer Response: {response}")

    parts = response.split(",")

    if len(parts) == 3:
      info1, info2, token = parts

      print(f"ONT Model: {info1}")
      print(f"ONT Serial: {info2}")
      print(f"Token: {token}")
    else:
      print("Invalid server response.")

  except ConnectionRefusedError:
    print("Connection refused. Is the server running?")
  except socket.timeout:
    print("Connection timed out.")
  except OSError as e:
    print(f"Socket error: {e}")


if __name__ == "__main__":
  main()
