# NOT YET FETCHED. Hercules VM list not fetched yet.
# Do NOT copy Ashwathama VMs into this file. Do NOT guess VM IDs,
# names, CPU, RAM or disks. Fetch live first:
#   python3 fetch.py --site hercules --node <discovered node name> \
#     --out out/hercules_vms_config.csv \
#     --tfvars-v1plus hercules-v1plus.auto.tfvars \
#     --inventory-out out/hercules_vms_inventory.csv
# Then copy the generated v1plus tfvars over this file as
# terraform/hercules/vms.auto.tfvars and run terraform fmt, then plan.
# Until then this file is intentionally empty: vms = {} and
# templates = {}, so this folder validates and plans zero resources.
vms = {}

templates = {}
