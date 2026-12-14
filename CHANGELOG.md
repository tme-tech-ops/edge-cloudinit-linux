# Changelog for edge-cloudinit-linux

All notable changes to this blueprint are recorded here. The version is also
the catalog revision to upload the blueprint as (see the README).

## 1.3.0.0 - 2026-12-13

DDPC clusters, and one upload for both blueprints. Needs
`edge-cloudinit-utility-vm` 1.3.0.0 or a later 1.x revision.

- Changed: `utility_blueprint_revision` defaults to 1.3.0.0, which keeps VMs
  reachable after they move to another cluster node. To get this for running
  VMs, update the deployment with this input set to 1.3.0.0.
- Fixed: an additional disk with the suggested path failed on a cluster
  ("dataStore /DataStore0 status is not online: OFFLINE"). Disk Path now starts
  empty, and empty means the datastore of the VM's OS disk (VM 1 and VMs 2-10).
  Disks of running deployments keep the path they have.
- Added: an update is refused, with the reason and before any VM changes, when it
  would change a VM that moved to another node and was never changed before.
  On DDPC 4.4 that change would remove the VM's management NIC for good. VMs
  created with utility 1.3.0.0 don't have this problem: they are restarted once
  during the install to prevent it.
- Added: the package `edge-cloudinit-linux-<version>-all.zip` on the release
  page uploads this blueprint and the utility in one go, with the right names and
  revisions. `tools/build_package.py` builds it from the two release zips.
- Added: README section "On a cluster" (moving VMs, HA groups, datastores).
- Docs: the description of a disk's name says that it needs at least 3 characters.

## 1.2.0.0 - 2026-10-31

Deployment updates (Day-2). Needs `edge-cloudinit-utility-vm` 1.2.0.0 or a
later 1.x revision.

- Added: `utility_blueprint_revision` (default 1.2.0.0) pins the utility
  blueprint revision the VMs use. Before, every update moved the VMs to the
  newest utility revision in the catalog, even with no change, so uploading a
  new utility revision changed running VMs. To move to a newer utility
  revision, update this input.
- Fixed: an update with no change still updated every VM. The VM components
  received null for hidden inputs (passthrough lists, additional disks),
  which never matched the utility deployment's stored values. They now
  receive explicit values.
- Fixed: a changed segment or NAT rule never reached the VM. These were
  computed once at install by `prep_config`; they are now computed from the
  inputs on every update (VMs 2-10 too: each picks its own settings by VM
  name). `prep_config` and `add_vm_prep_config` report no drift, so an update
  never re-runs them.
- Fixed: the cloud-init password hash changed on every run of `prep_config`
  (new random salt), which made the VMs' cloud-init look changed. The salt is
  now derived from the deployment ID.
- Fixed: the aggregated `base_vm` / `additional_vm` capabilities are read
  from the VM deployments again after an update.
- Fixed: in the update form, VM 2-10 static IP, gateway and DNS fields could
  show for VMs that don't exist, prefilled with "null", and block the form.
  They are now hidden with their VM, and the IP patterns accept the stored
  null values.
- Added: `update_checks` fails an update that would shrink a VM's OS disk or
  an additional disk ("Disks can only grow"), with the VMs left as they are.
  With "Run automatic reinstall" the Endpoint's refusal used to make the
  orchestrator delete and recreate the VM.
- Added: `update_checks` warns at the start of an update when an app deployed
  on a VM will block it: the update changes something and Force is off, or a
  VM deployment needs a repair (heal) that DAP refuses while an app is on it.
  Before, the update retried for about 20 minutes before failing. The warning
  never fails the update.
- Changed: only inputs that a running VM can apply are updatable: vCPUs,
  memory, OS disk size (grow only), primary segment, NAT port forwarding and
  additional disks (base VM and VMs 2-10), plus the utility revision.
  Everything set by cloud-init or at creation (names, OS image, user,
  password, IP settings, number of VMs, additional NICs, passthrough, disk
  controller) is locked. See "Updating a deployment" in the README.
- Changed: every input constraint has an error message; list inputs declare
  their item type. `CHANGELOG.yaml` is now `CHANGELOG.md`.

## 1.1.5.0

Release and tag restructure (2026-11-01). No code change.

- The `rel-4.2.0.0` tag is now `1.1.5.0`, on the same commit (`c2a6bd7`): the
  snapshot tested on DAP 2.0.0.1 with DDPC 4.2.0.0. That code predates this
  changelog and the version labels.
- The `rel-4.3.0.0` tag (1.1.0.4) is removed; 1.2.0.0 is the release for DAP
  2.1.1.0 with DDPC 4.3.0.0.
- Tags are now blueprint versions. Each has a GitHub release named after the
  DAP and DDPC versions it was tested on, with an upload-ready zip.

## 1.1.0.4

- Populate base and additional VM aggregate capabilities with non-sensitive VM
  details from current utility VM capability fields.

## 1.1.0.3

- Return the VM password secret name from capabilities instead of exposing its
  resolved plaintext value.

## 1.1.0.2

- Handle null optional list inputs during single-VM and multi-VM configuration
  preparation.
- Centralize plugin imports and resolve the binary image access token directly
  from its typed secret.

## 1.1.0.1

- Baseline release for DDPC EdgeOS 4.2.0.0 compatibility.
