# JF/AF ONT–STB Authentication Protocol Emulator

A Python-based implementation of the TCP authentication exchange observed between JF/AF Optical Network Terminals (ONTs) and J Set-Top Boxes (STBs).

This project consists of two components:

- **Server (`server.py`):** Emulates the ONT authentication service by processing STB authentication requests, generating HMAC-SHA256 tokens, and returning ONT identification details.
- **Client (`client.py`):** Sends authentication requests to the server and displays the returned ONT information and authentication token.

The implementation is intended for protocol analysis, testing, and understanding the authentication mechanism independently of the physical ONT hardware.

## How It Works

The authentication exchange follows a simple TCP request-response mechanism.

1. The STB (or client emulator) discovers the authentication server through DNS.
2. The client establishes a TCP connection to the server on port `54321` by default.
3. The client sends its RSN and model number in the following format:

   ```text
   <STB_RSN>,<STB_MODEL>
   ```

4. The server parses the request and generates an HMAC-SHA256 authentication token.

   **Token generation:**

   ```python
   data = (rsn + model + key).encode()

   hmac_result = hmac.new(
       key.encode(),
       data,
       hashlib.sha256
   ).digest()

   token = base64.b64encode(hmac_result).decode()
   ```

5. The server responds with the ONT model, ONT serial number, and generated token:

   ```text
   <ONT_MODEL>,<ONT_SERIAL>,<TOKEN>
   ```

6. The client receives and parses the response.

## Project Structure

```text
.
├── server.py    # ONT authentication server emulator
├── client.py    # STB authentication client
└── README.md
```

## Requirements

- Python 3.8 or later
- No third-party Python dependencies

All required modules are available in the Python standard library.

## Installation

Clone the repository:

```bash
git clone https://github.com/JFC-Group/jont-stb-bind.git
cd jont-stb-bind
```

No additional package installation is required.

## Usage

### 1. Start the Server

Run the server with its default configuration:

```bash
python server.py
```

Default configuration:

| Argument | Default value | Description |
| --- | --- | --- |
| `--model` | `JCOW414` | ONT model number |
| `--serial` | `RSXXXXXXX012345` | ONT serial number |
| `--host` | `127.0.0.1` | Server bind address |
| `--port` | `54321` | Server listening port |
| `--key` | `BdnVIXawmvMMaW10` | HMAC secret key |

#### Custom Configuration

```bash
python server.py \
  --model JCOW414 \
  --serial RS123456789 \
  --host 0.0.0.0 \
  --port 54321 \
  --key "BdnVIXawmvMMaW10"
```

Display available arguments:

```bash
python server.py --help
```

### 2. Run the Client

The client requires two mandatory arguments:

- `--rsn`: STB serial number (RSN).
- `--model`: STB model number.

Optional arguments:

- `--host`: Authentication server address.
- `--port`: Authentication server port.

#### Example

```bash
python client.py \
  --rsn R123456789 \
  --model STB001
```

Connect to a custom server:

```bash
python client.py \
  --rsn R123456789 \
  --model STB001 \
  --host 192.168.29.1 \
  --port 54321
```

Display available arguments:

```bash
python client.py --help
```

## Example Output

### Server

```text
Server listening on 127.0.0.1:54321
ONT Model: JCOW414
ONT Serial: RS123456789

Accepted connection from ('127.0.0.1', 54321)
Received message: R123456789,STB001

STB Serial: R123456789
STB Model: STB001
Generated Token: <BASE64_TOKEN>

Sending response: JCOW414,RS123456789,<BASE64_TOKEN>
```

### Client

```text
Server Response: JCOW414,RS123456789,<BASE64_TOKEN>

Device Info 1: JCOW414
Device Info 2: RS123456789
Token: <BASE64_TOKEN>
```

## DNS Configuration

J STBs may attempt to resolve the following hostnames during their network validation process:

| Hostname |
| --- |
| `jiofiber.local.html` |
| `jiofiber.casBlock.html` |
| `jioidu.local.html` |

The server emulator itself implements only the TCP authentication exchange. DNS resolution and hostname redirection must be configured separately.

For a controlled test environment, configure the relevant DNS records to point to the machine running the authentication server.

Ensure that the server is listening on an address reachable by the STB.

## Technical Details

| Property | Value |
| --- | --- |
| Transport protocol | TCP |
| Default port | `54321` |
| Request format | `RSN,MODEL` |
| Response format | `ONT_MODEL,ONT_SERIAL,TOKEN` |
| Hash algorithm | HMAC-SHA256 |
| Token encoding | Base64 |
| Dependencies | Python standard library |

## Limitations

- This implementation reproduces the observed request-response logic, not necessarily the complete JF/AF authentication infrastructure.
- DNS configuration is outside the scope of the server and client scripts.
- The implementation does not establish that a generated response will be accepted by a physical J STB.
- The server uses a simplified TCP message-handling implementation and does not implement a formal message-framing protocol.
- The configured HMAC key and token-generation procedure should be independently verified against the actual protocol.

## Disclaimer

This project is intended for educational purposes, authorized network testing, and protocol research.

It is an independent implementation and is not affiliated with, endorsed by, or supported by Reliance Jio.

Use only on networks and devices you own or have explicit authorization to test.
