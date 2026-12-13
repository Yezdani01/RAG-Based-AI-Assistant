#!/bin/zsh
cd "${0:A:h}"
exec .venv/bin/python -m streamlit run UI/app.py
