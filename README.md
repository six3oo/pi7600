# pi7600-gps: GPS-only SIM7600 client

Based on the original pi7600 by dazemc.
[GitHub Repository](https://github.com/dazemc/pi7600)

## Overview

This repo is intended to be used as a submodule, and as such has been intentionally stripped down to one purpose: query and return GNSS/GPS information from a Waveshare SIM7600 HAT using AT commands.

## Features

- **GPS Data**: Query `AT+CGPSINFO` and return the raw GNSS response string.
- **REST API**: Minimal FastAPI app exposing `GET /gps`.

## Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
  - [GPS `GET /gps`](#gps-gps)
  - [Health `GET /health`](#health-health)
- [Environment](#environment)
- [Resources](#resources)
- [Contributing](#contributing)
- [License](#license)

## Installation

- This repo depends on git submodules (the vendored `pi7600/` driver, which itself has its own nested submodule). After cloning, initialize them:

  ```bash
  git submodule update --init --recursive
  ```

- Python deps are defined in requirements.txt. Either install them directly:

  ```bash
  pip install -r requirements.txt
  ```

  or use `./setup.sh`, which creates a `pi7600-venv` virtualenv (as root) and installs requirements.txt into it.

## Usage

To run the API:

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

OR

```bash
./start.sh
```

Either command starts the API server at `http://localhost:8001`.

The API queries the SIM7600 over its AT-command serial port (commonly `/dev/ttyUSB2`).

## API Endpoints

### GPS `/gps`

- **Method**: `GET`
- **Description**: Queries `AT+CGPSINFO` (opening a GPS session first if one isn't already running) and returns the raw response string. The response is *not* parsed into separate lat/lon/altitude fields — it's the SIM7600's raw `+CGPSINFO: <lat>,<N/S>,<lon>,<E/W>,<date>,<UTC time>,<alt>,<speed>,<course>` line.
- **Query params**: `retries` (int, 1-30, default 10) — how many `AT+CGPSINFO` attempts to make before giving up.

Example:

```bash
curl "http://localhost:8001/gps?retries=10"
```

Example response when a fix is available:

```json
{
  "raw": "+CGPSINFO: 3113.343286,N,12121.234064,E,250311,072809.0,44.1,0.0,0"
}
```

Example response when the GPS session is active but no signal has been acquired yet:

```json
{
  "raw": "GPS is active but no signal was found"
}
```

If the GPS session can't be opened or no answer is received after `retries` attempts, the endpoint returns an HTTP `502` with an error `detail` instead of a `200` response.

### Health `/health`

```bash
curl http://localhost:8001/health
```

## Environment

The vendored `pi7600` submodule hardcodes its serial device and baud rate (see `pi7600/pi7600/Globals.py`: `COM`, `BAUDRATE`) rather than accepting them as constructor arguments or environment variables. There are currently no `SIM7600_PORT`/`SIM7600_BAUD` overrides — if your hardware is wired to a different serial device, change `Globals.py` directly.

Example:

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

## Resources

- [SIM7600G-H 4G HAT Product Page](https://www.waveshare.com/wiki/SIM7600G-H_4G_HAT_(B))
- [SIM7600 AT Command Manual](https://www.waveshare.net/w/upload/6/68/SIM7500_SIM7600_Series_AT_Command_Manual_V2.00.pdf)

## Contributing

This fork is scoped to GPS-only behavior.

## License

MIT license

---

*Note: This module only provides GPS querying/parsing; all other modem/app features were removed.*
