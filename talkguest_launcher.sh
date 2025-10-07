#!/bin/bash

# TalkGuest Desktop Launcher
# Simple wrapper for desktop environments

# Change to the correct directory
cd "/home/janmarxen/Documents/Career ／ Academics/Projects/talkguest_automate"

# Initialize conda
if [ -f "$HOME/miniforge3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniforge3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
fi

# Activate environment
conda activate talkguest_etl 2>/dev/null

# Check if activation was successful
if [ "$CONDA_DEFAULT_ENV" != "talkguest_etl" ]; then
    # Show error in GUI if possible
    if command -v zenity &> /dev/null; then
        zenity --error --text="Erro: Não foi possível activar o ambiente conda 'talkguest_etl'.\n\nPor favor execute o SETUP primeiro ou active o ambiente manualmente."
    elif command -v kdialog &> /dev/null; then
        kdialog --error "Erro: Não foi possível activar o ambiente conda 'talkguest_etl'.\n\nPor favor execute o SETUP primeiro ou active o ambiente manualmente."
    else
        # Fallback to terminal
        echo "ERRO: Não foi possível activar o ambiente conda 'talkguest_etl'"
        echo "Por favor execute o SETUP primeiro ou active o ambiente manualmente."
        read -p "Prima Enter para sair..."
    fi
    exit 1
fi

# Launch the GUI
python RUN_GUI.py

# If there's an error, show it
if [ $? -ne 0 ]; then
    if command -v zenity &> /dev/null; then
        zenity --error --text="Erro ao executar TalkGuest.\n\nVerifique se todos os ficheiros estão presentes e se o ambiente Python está configurado correctamente."
    elif command -v kdialog &> /dev/null; then
        kdialog --error "Erro ao executar TalkGuest.\n\nVerifique se todos os ficheiros estão presentes e se o ambiente Python está configurado correctamente."
    fi
fi
