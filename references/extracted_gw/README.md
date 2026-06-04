# Extracted GW References

These folders unpack the recommended `.gw` projects so agents can inspect them without opening binary zip files.

Read order:

1. `simple_s2s3_direct/SUMMARY.md`
2. `simple_s2s3_direct/project.json`
3. `four_ir_junction/SUMMARY.md`
4. `four_ir_junction/project.json`
5. `base_iotb_project/SUMMARY.md` only when changing the packaging base

The `.gw` files in `assets/` remain the copyable source packages. These extracted folders are read-oriented references.

Regenerate an extracted folder with:

```powershell
python "$skillDir\scripts\extract_gw_project.py" "$skillDir\assets\examples\AI试验-最简S2S3直线循迹-无state.gw" "$skillDir\references\extracted_gw\simple_s2s3_direct"
```
