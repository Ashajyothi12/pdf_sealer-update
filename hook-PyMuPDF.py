from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

# Collect all PyMuPDF data files and libraries
datas = collect_data_files('PyMuPDF')
binaries = collect_dynamic_libs('PyMuPDF')