#!/bin/bash
cd "$(dirname "$0")"

python3 -m streamlit run app.py

echo ""
echo "Streamlit app stopped."
read -p "Press Enter to close..."