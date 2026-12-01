import shutil
from pathlib import Path

dist_dir = Path("dist/HostelERP").resolve()
zip_output = Path("dist/HostelERP_v2.0.0_Windows_x64").resolve()

print(f"Archiving {dist_dir} into {zip_output}.zip ...")
shutil.make_archive(str(zip_output), "zip", root_dir=str(dist_dir.parent), base_dir="HostelERP")

final_zip = Path(str(zip_output) + ".zip")
print(f"Archive created: {final_zip}")
print(f"Archive size: {final_zip.stat().st_size / (1024*1024):.2f} MB")
