# Coalescence

The suites call the collision kernels of `CollisionKernel` (Golovin, sedimentation, Long, Hall, Brownian, geometric) and the Beard-Grover and Erfani-Mitchell riming efficiencies. They check form, symmetry, sign, monotonicity, bounds and cutoffs on the host (Scalar) and through the AMReX device path (Kernel).

Suites: `CoalescenceKernel`, `CoalescenceScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`CoalescenceKernel.KernelPropertiesHoldOnDevice <unit-coalescencekernel-kernelpropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`CoalescenceScalar.KernelPropertiesHoldOnHost <unit-coalescencescalar-kernelpropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-coalescencekernel-kernelpropertiesholdondevice)=
### `CoalescenceKernel.KernelPropertiesHoldOnDevice`

prove the collision and riming-efficiency kernels are callable through the AMReX device path and satisfy the same physical properties as the host scalar test, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/Coalescence/ERF_GTestCoalescenceKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Coalescence/ERF_GTestCoalescenceKernel.cpp#L29).

(unit-coalescencescalar-kernelpropertiesholdonhost)=
### `CoalescenceScalar.KernelPropertiesHoldOnHost`

ERF's super-droplet collisions use the kernels in Source/Particles/ERF\_SuperDropletPCCoalescence.H (CollisionKernel). This checks the Golovin additive form, the symmetry / non-negativity / zero-at-no-shear / monotonicity of the sedimentation, Long, Hall and Brownian kernels, the exact form of the geometric kernel, and the bounds and cutoffs of the Beard-Grover and Erfani-Mitchell riming efficiencies -- all on the host.

Source: [`Tests/Unit/Microphysics/SDM/Coalescence/ERF_GTestCoalescenceScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Coalescence/ERF_GTestCoalescenceScalar.cpp#L14).

