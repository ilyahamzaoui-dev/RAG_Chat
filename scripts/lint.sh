#!/bin/bash
set -e

echo "Running isort..."
isort app tests

echo "Running mypy..."
mypy app

echo "✓ Linting complete!"
