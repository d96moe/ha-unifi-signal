# UniFi Network with client signal strength sensors

Home Assistant's core [UniFi Network](https://www.home-assistant.io/integrations/unifi)
integration, unchanged, plus one addition: an option that creates a **signal strength
sensor (dBm) for every wireless client**.

It installs as a custom integration with the same domain (`unifi`), so it replaces the
core integration and keeps your existing UniFi config entry, entities and history.

## What it adds

- Option **"Signal strength sensors for wireless clients"** under the integration's
  options (More options). Off by default.
- With it on, each wireless client gets `sensor.<client>_signal_strength`:
  device class *signal strength*, unit dBm, state class *measurement* (long-term
  statistics), diagnostic entity category.
- The client device tracker also carries a `signal` attribute.

Everything else is core's integration for the Home Assistant release in
[`UPSTREAM_VERSION`](UPSTREAM_VERSION).

## Installation

1. Marketplace (HACS): add this repository as a custom repository, type *Integration*.
2. Install **UniFi Network (signal strength fork)** and restart Home Assistant.
3. Settings → Devices & services → UniFi Network → Configure → enable the option.

Home Assistant logs a warning that a custom integration overrides `unifi`; that is
expected. To go back to core, remove the custom integration and restart.

## Versions

A release is `<core version>.<n>`, for example `2026.12.2.1`: core's integration from
Home Assistant 2026.12.2 plus this fork's patch, fork release 1. Each release requires
at least that Home Assistant version (set in `hacs.json`), so Marketplace offers an
update only once Home Assistant itself is new enough.

## How it is maintained

- Branch `upstream`: core's pristine integration, taken from the PyPI wheel of each
  Home Assistant release (it includes the generated translations), plus core's UniFi
  tests from the matching git tag.
- Branch `main`: `upstream` merged in, plus the fork's patch, tests and CI.
- A weekly CI job snapshots each new stable core release onto `upstream`, merges it
  into `main`, and releases only when hassfest and the full test suite pass.

See [ci/README.md](ci/README.md) for the details.

## License

Apache License 2.0, like Home Assistant. The integration code is Home Assistant's
(© the Home Assistant authors); this repository only adds the signal strength option.
