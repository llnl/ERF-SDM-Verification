# Quick start

1. Clone this repository on a filesystem that every machine mounts.
2. Make a Python environment with the packages of `requirements.txt`
   (`python3 -m venv /path/to/venv && /path/to/venv/bin/pip install -r requirements.txt`, with
   the Python of the machine's `env.sh`).
3. Set the environment variables, for example in the shell start-up file (`./sdmverify info
   --variables` lists them):

   ```console
   export ERF_SDM_VERIF_PATH=/path/to/shared/results
   export ERF_SDM_VERIF_SCRATCH=/path/to/scratch/of/this/machine
   export ERF_SDM_VERIF_LCBANK=mybank
   export ERF_SDM_VERIF_GOLD_FILES=/path/to/gold-files
   export ERF_SDM_VERIF_VENV=/path/to/venv
   ```

4. On each machine, load its environment and check what the workflow reads:

   ```console
   source machines/<machine>/env.sh
   ./sdmverify info
   ```

5. Start a cycle on the newest `ERF` `development` commit:

   ```console
   ./sdmverify cycle new --erf-ref development
   ```

6. Advance it on each machine, by hand or from a periodic trigger:

   ```console
   ./sdmverify tick              # --no-submit writes the job scripts without submitting
   ./sdmverify status
   ```

7. Write the results pages when the cycle has finished:

   ```console
   ./sdmverify report
   ```
