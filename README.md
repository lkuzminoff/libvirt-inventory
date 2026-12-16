# libvirt-inventory

Turn local KVM domain XML exports into one CSV before a maintenance window. Uses Python 3.10+ and the standard library. No connection to a hypervisor is needed to run the example.

```sh
python3 inventory.py demo.xml
python3 -m unittest -v
```

```csv
domain,max_vcpus,memory_mib,disks,interfaces
db-lab,4,8192.0,1,1
```

## On a Linux host

From a private directory, export a domain you administer with `virsh dumpxml --inactive my-vm > my-vm.xml`. Then run `python3 inventory.py ./*.xml > inventory.csv`. Keep exports and reports private. XML can contain host paths, network identifiers and credentials.

The report counts configured vCPU capacity even when fewer cores are active. It reads the memory element, excludes CD-ROMs and counts interface definitions. It does not measure live utilization. Unknown units or invalid XML stop the run with status 2 before any CSV is printed. Use only trusted XML.
