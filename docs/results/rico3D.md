# rico3D

3D warm RICO trade cumulus (van Zanten et al. 2011) for 24 h with recycled super-droplets, Kessler control

Processes: condensation, evaporation, coalescence, sedimentation.

## matrix

Result: <span class="sdmv-red">run failed</span>. m000: 40002: amrex::Abort::3::CUDA error 700 in file AMReX_GpuDevice.cpp line 188: an illegal memory access was encountered; m001: 14213: amrex::Abort::3::CUDA error 700 in file AMReX_GpuDevice.cpp line 188: an illegal memory access was encountered; m002: incomplete; job(s) 592348 did not complete

## tuolumne

Result: <span class="sdmv-green">pass</span>. 14 green

| Metric | Test | Result | Value |
|---|---|---|---|
| lwp_sdm | ensemble | pass | p 0.904, deviation 3, calibration_max 22 |
| rwp_sdm | ensemble | pass | p 0.798, deviation 3.47, calibration_max 17.2 |
| cloud_cover_sdm | ensemble | pass | p 0.875, deviation 2.24, calibration_max 10.3 |
| cloud_top_sdm | ensemble | pass | p 0.792, deviation 2.25, calibration_max 7.87 |
| precip_sdm | ensemble | pass | p_mean 0.482, p_var 0.676, t 0.714 |
| qc_sdm | ensemble | pass | p 0.209, deviation 2.7, calibration_max 7.36 |
| qr_sdm | ensemble | pass | p 0.18, deviation 2.48, calibration_max 9.03 |
| lwp_bulk | ensemble | pass | p 0.877, deviation 2.54, calibration_max 6.05 |
| rwp_bulk | ensemble | pass | p 0.421, deviation 3.57, calibration_max 10.2 |
| cloud_cover_bulk | ensemble | pass | p 0.697, deviation 1.5, calibration_max 15.5 |
| cloud_top_bulk | ensemble | pass | p 0.888, deviation 1.87, calibration_max 27.5 |
| precip_bulk | ensemble | pass | p_mean 0.814, p_var 0.709, t 0.238 |
| qc_bulk | ensemble | pass | p 0.363, deviation 2.41, calibration_max 42.7 |
| qr_bulk | ensemble | pass | p 0.404, deviation 1.56, calibration_max 4.73 |

![lwp_sdm on tuolumne](figures/rico3D_tuolumne_lwp_sdm.svg)

![rwp_sdm on tuolumne](figures/rico3D_tuolumne_rwp_sdm.svg)

![cloud_cover_sdm on tuolumne](figures/rico3D_tuolumne_cloud_cover_sdm.svg)

![cloud_top_sdm on tuolumne](figures/rico3D_tuolumne_cloud_top_sdm.svg)

![precip_sdm on tuolumne](figures/rico3D_tuolumne_precip_sdm.svg)

![qc_sdm on tuolumne](figures/rico3D_tuolumne_qc_sdm.svg)

![qr_sdm on tuolumne](figures/rico3D_tuolumne_qr_sdm.svg)

![lwp_bulk on tuolumne](figures/rico3D_tuolumne_lwp_bulk.svg)

![rwp_bulk on tuolumne](figures/rico3D_tuolumne_rwp_bulk.svg)

![cloud_cover_bulk on tuolumne](figures/rico3D_tuolumne_cloud_cover_bulk.svg)

![cloud_top_bulk on tuolumne](figures/rico3D_tuolumne_cloud_top_bulk.svg)

![precip_bulk on tuolumne](figures/rico3D_tuolumne_precip_bulk.svg)

![qc_bulk on tuolumne](figures/rico3D_tuolumne_qc_bulk.svg)

![qr_bulk on tuolumne](figures/rico3D_tuolumne_qr_bulk.svg)

