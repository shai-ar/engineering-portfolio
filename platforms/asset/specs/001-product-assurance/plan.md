# Implementation plan · 001-product-assurance

## Constitution check

Trust the person invoking ASSET to control the tested origins and synthetic inputs. Untrusted plan fields must not become executable code, navigation destinations on another origin, arbitrary headers or unbounded traffic. Treat application JavaScript as trusted test content and use network isolation for stronger confinement.

## Architecture

A strict versioned JSON plan feeds the CLI and typed JavaScript API. Each product owns one origin. Independent HTTP assertions and isolated Playwright contexts yield the same result model. Run products and checks serially so traffic overlaps only inside an explicitly selected performance stage. Drive local fixtures with a closed worker pool. Derive browser findings with axe-core and parse SOAP through namespace-aware XML events. Render reports from selected evidence fields only.

## Delivery decisions

Use one TypeScript runtime for configuration, browser automation, protocols and reporting. Publish compiled JavaScript, declarations and a JSON Schema. This avoids separate configuration parsers across language bindings. Other runtimes can invoke the CLI and consume versioned JSON. Keep the application and image version identical. Revert consumers to a prior tested version or immutable digest if a release fails.
