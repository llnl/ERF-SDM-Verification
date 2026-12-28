# Activates the Python environment named by ERF_SDM_VERIF_VENV, when it is set.
# Without it, the python3 of the loaded modules must have the packages of requirements.txt.
if [[ -n "${ERF_SDM_VERIF_VENV:-}" ]]; then
  source "${ERF_SDM_VERIF_VENV}/bin/activate"
fi
