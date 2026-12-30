# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **BREAKING — `arillso.system` dependency floor raised to `>=3.0.0`** in
  `galaxy.yml` and the Molecule `requirements.yml` files. CI already installs
  and tests the 3.x line; the old `>=1.0.0` admitted releases this collection
  is never tested against. Upgrade `arillso.system` to 3.x before upgrading
  this collection.

### Removed

- **BREAKING — ansible-core 2.18 and 2.19 support**: both branches are end of
  life. `requires_ansible` in `meta/runtime.yml` is now `">=2.20.0"`, every
  role's `min_ansible_version` is `"2.20"`, and `README.md`,
  `CONTRIBUTING.md` and `requirements.txt` state the same floor. The sanity
  matrix in `pull-request.yml` and `merge.yml` runs the maintained branches
  `stable-2.20`, `stable-2.21` and `stable-2.22`. Upgrade ansible-core to 2.20
  or later; the Python floor on the control node stays at 3.12.

### Fixed

- **`docker` and `docker_compose_v2` no longer trip ansible-lint
  `no-handler` in consuming projects.** The systemd reload after removing the
  prune units (`docker`) and the legacy `docker-compose@` unit
  (`docker_compose_v2`) is now a handler instead of a task gated on
  `is changed`. Both roles flush it right after the removal, so the reload
  still runs before the next task. `no-handler` is no longer skipped in
  `.ansible-lint`. The flush also runs handlers the calling play notified
  before the role, at that point instead of at the end of the play.
- **`docker_compose_v2` removes the legacy `docker-compose@` unit on every
  host.** The cleanup only ran when the role managed a Compose project, so
  hosts that only got the packages kept the broken template unit and its
  instances.

### Security

- **`fleet` masks its loops over GitRepo and token credentials.** The tasks
  that create the GitRepo namespaces, apply the GitRepos and display the
  GitRepo and `ClusterRegistrationToken` results looped over entries containing
  `git_token`, `git_ssh_private_key` or the retrieved token Secret without
  `no_log: true`, so callbacks and job logs could receive the values. Failures
  of these tasks now report a censored result, and the two display tasks no
  longer print their message. Rotate the affected credentials after upgrading
  if your logs or traces are readable by others.

## [3.1.0] - 2026-12-06

### Added

- Every role's `main` entry point carries an `examples` playbook snippet,
  rendered on the role page by antsibull-docs. A unit test checks that each
  example calls its role and that its top-level role `vars` are
  declared options.

### Fixed

- **docker**, **k3s**: `argument_specs.yml` documented the role defaults
  incompletely or with values that differed from `defaults/main.yml`, so the
  role pages showed no or wrong defaults. docker now documents
  `docker_daemon_base`, `docker_daemon` and `docker_systemd_units`; k3s
  documents `k3s_version`, `k3s_role` and `k3s_node_name` as optional with
  their defaults instead of `required`, and `k3s_token_file` and
  `k3s_required_packages` with the actual templated values. A unit test keeps
  both files in sync for every role.
- **docker**: the `docker_daemon` description on the role page now names the
  `log-opts` keys for log rotation (`max-size`, `max-file`) and states that
  they need `log-driver: json-file` or `local`, because the base default
  `journald` does not support them.
- **k3s**, **fleet**: the README Quick Starts set variables the roles never
  read (`k3s_server_config`, `fleet_namespace`), so a copied Quick Start ran
  but silently dropped the setting. They now match the `examples` of the
  argument specs (`k3s_server_init`, `fleet_enable_gitrepos` with
  `fleet_gitrepos`).
- **k3s**: `argument_specs.yml` no longer declares the entry points
  `server_init`, `server_join` and `agent`. They had no task file, so
  `tasks_from` on them always failed; use `main` with `k3s_role` and
  `k3s_server_init`. Unit tests check that every README Quick Start sets only
  declared options and that every entry point has a task file.
- **filter plugins**: removed `plugins/filter/DOCUMENTATION.yml`. It was no
  valid side-car file, so antsibull-docs 2.29 treated it as a filter named
  `DOCUMENTATION` and rendered an error page for it. The filter docs come from
  the DOCUMENTATION, EXAMPLES and RETURN blocks in the Python modules.
- **to_camel_case** filter: the filter moved to its own file
  `plugins/filter/to_camel_case.py`, because `ansible-doc` and antsibull-docs
  read only one DOCUMENTATION block per file and showed the
  `fleet_transform_targets` docs for it.

## [3.0.1] - 2026-11-21

### Fixed

- **helm**: the install Job wait failed on the first run after upgrading to
  3.0.0, for every chart a 2.x run had deployed without `bootstrap: true`.
  Since 3.0.0 the role sends `bootstrap: false` explicitly, so the HelmChart
  spec counted as changed and the wait expected a new Job, but the k3s Helm
  controller only replaces the Job when the rendered Job changes and kept the
  completed one. Top-level spec fields that are `false`, `""` or null are now
  treated as unset when comparing the spec before and after the deploy.

## [3.0.0] - 2026-11-21

Contains breaking changes.

### Fixed

- **docker_login**: `docker_login_state`, `docker_login_config_path` and
  `docker_login_use_ssh_client` are now passed to the module; before, logout
  and a custom config path had no effect. `docker_login_state` is limited to
  `present` / `absent`.
- **docker_login**: the role fails early when `docker_login_username` or
  `docker_login_password` is empty and `docker_login_state` is `present`.
- **docker_login**: README Quick Start used the nonexistent
  `docker_login_registries`; it now shows the real single-registry variables.
- **docker_login**: argument_specs now state that `docker_login_tls` and
  `docker_login_validate_certs` cover the Docker daemon connection, not the
  registry.

- **docker**: the prune timers are now started, not only enabled. Before, they
  stayed inactive until the next reboot.
- **docker**: the apt repository no longer hardcodes `architectures: amd64`, so
  arm64 hosts get packages.
- **docker**: the EL pin is now `docker-ce-<version>-*`. The old
  `docker-ce-<version>*` also matched e.g. 28.5.20 for 28.5.2.
- **docker**: `live-restore` is forced to `false` on swarm nodes, where the
  swarm cluster component fails to start with it.
- **docker**: Debian and Ubuntu share one install task file and one vars file.
  The key moves to `/etc/apt/keyrings/docker.asc` on both, is fetched with
  become before any `apt-get update` and refreshes the apt cache when Docker
  rotates it. Distributions other than Debian, Ubuntu and Raspbian now fail
  early with a clear message.
- **docker**: the `python3-debian` install no longer refreshes the apt cache on
  every run (`cache_valid_time: 3600`). Raspbian keeps its own Docker
  repository.
- **docker_compose_v2**: the role installed a `docker-compose@.service`
  template that called the Compose v1 binary `/usr/bin/docker-compose`, which
  the role never installs, so the unit could not start. The unit is removed,
  together with any instance enabled by hand. **Upgrade note:** restart after
  a reboot comes from the `restart:` policy in the compose file.
- **docker_compose_v2**: the EL pin is now
  `docker-compose-plugin-<version>-*`. The old `docker-compose-plugin-<version>*`
  also matched e.g. 5.8.10 for 5.8.1.
- **docker_compose_v2**: failures of the template and compose tasks are no
  longer swallowed by a `rescue` that only printed a debug message; the play
  now fails.
- **docker_compose_v2**: the compose file is written to
  `docker_compose_v2_directory`, the same path the module runs against;
  before, an overridden `docker_compose_v2_directory` split file and project.
- **docker_compose_v2**: with `docker_compose_v2_use_file`, `state: absent`
  (and `stopped`/`restarted`) works without `docker_compose_v2_config`, from
  the compose file of an earlier run. `state: absent` on a host without that
  file skips the module instead of failing.
- **docker_compose_v2**: `docker_compose_v2_timeout: 0` is passed to the
  module instead of being dropped.
- **docker_compose_v2**: an unsupported distribution and a missing or invalid
  `docker_compose_v2_project` in file mode now fail with a clear assert.
- **docker_compose_v2**: the README Quick Start no longer pins the dropped
  version `2.23.0`.

- **fleet workspaces never became ready**: FleetWorkspace has no spec and no
  Ready condition. The role no longer sends `displayName`/`description` and
  no longer waits 300 s per workspace before failing.
- **fleet target label keys were camelCased**: `fleet_transform_targets` left
  `match_labels: {env_type: prod}` as `matchLabels: {envType: prod}`, so the
  selector matched no cluster. The content of `match_labels`, `labels`,
  `annotations`, `values`, `namespace_labels`, `namespace_annotations` and
  `template_values` is now passed through unchanged, and
  `to_camel_case` no longer upper-cases letters after a digit (`node_k8s`
  became `nodeK8S`).
- **fleet public GitRepos referenced a missing Secret**: `clientSecretName` is
  only set when credentials or `client_secret_name` are given. The auth Secret
  uses `client_secret_name` as its name when set.
- **fleet auth Secret written before its namespace existed** on a fresh
  cluster.
- **fleet auth Secrets ignored `fleet_state: absent`** and kept tokens and SSH
  keys in the cluster.
- **fleet items without `labels`** failed to template in bundles, clusters and
  workspaces.
- **fleet GitRepo ignored documented options**: `labels`, `force_update`,
  `keep_resources`, `image_scan_interval` and `image_scan_commit` now reach
  the CR. `paused`, `delete_namespace`, `disable_polling`, `webhook_secret`,
  `helm_secret_name_for_paths` and `bundles` were read but rejected by the
  argument spec; they are now declared.
- **fleet Bundle sent empty sub-objects**: `helm`, `kustomize`,
  `correctDrift`, `diff`, `rolloutStrategy` and `targets` are only sent when
  the item sets them. `helm.values` was read as the dict method instead of the
  key.
- **fleet GitRepo `correct_drift.keep_fail_history`** reached the API in
  snake_case and was dropped; it is now sent as `keepFailHistory`, as for
  Bundles.
- **fleet Cluster reported changed on every run**: empty `clientID`,
  `agentPrivateCA`, `privateRepoURL`, `agentEnvVars` and `templateValues` are
  omitted, and the Cluster is applied server-side.
- **fleet `auth` entry point** declared `fleet_git_*` variables it never
  read; it now declares `fleet_gitrepos`.

- **helm**: `--tags helm`, `helm-charts` or `kubernetes` now runs the included
  task files. The tags sat only on the dynamic includes, so a tagged run skipped
  every task inside them and deployed nothing.
- **helm**: `bootstrap: true` now sets `spec.bootstrap` on the HelmChart. Before,
  it only set a label that the k3s Helm controller never reads.
- **helm**: The install Job wait parses every Go duration (`1h`, `300s`,
  `1m30s`, `1.5h`); most of them used to evaluate to a 0-second wait. It waits
  for the chart's timeout or `helm_deployment_timeout`, whichever is longer, and
  a wait that runs into it fails at once instead of being retried
  `helm_validation_retries` times.
- **helm**: The wait no longer accepts the previous, completed install Job on an
  upgrade: when the deploy changed the HelmChart spec, it waits for a Job other
  than the one that existed before.
- **helm**: Chart definitions are validated before deploy: a missing `name` or
  `chart`, an unknown `repository` key without `repo`, or a timeout that is not
  a duration now fails instead of producing a HelmChart that fails inside the
  cluster. The rescue names each failed chart.
- **helm**: The Kubernetes Python client is installed only with
  `helm_enable_charts: true`, and the distribution path uses
  `ansible.builtin.package` instead of `apt`.

- **k3s: additional servers join instead of bootstrapping their own
  cluster.** Only the inventory decides which server initialises the cluster
  (first host of `k3s_controllers`, else `k3s_servers`, else standalone); a
  missing datastore no longer makes a new server `first_server`, and a set
  `k3s_server_url` never initialises. Secondary servers now get their
  `server:` URL from the inventory like agents. **Upgrade note:** a server
  that already bootstrapped its own cluster (`cluster-init` in its
  `config.yaml`) but is not the first inventory server now fails with a
  message instead of being rewritten into a joiner; reset it with
  `k3s-uninstall.sh` first. Deploy the first server before the others (an
  earlier play or `serial: 1`), since joining servers need its `node-token`.
- **k3s facts are read fresh.** `facts.yml` and `refresh_facts.yml` drop the
  facts cache before gathering, so the role and following plays no longer see
  pre-install state for up to `k3s_facts_cache_ttl` seconds. Error output of
  the facts script now fails the role with the script's message instead of a
  missing-attribute error.
- **k3s: root-only files are handled with `become`**: the `node-token`
  slurp and the facts script deployment no longer depend on play-level become.
- **k3s environment file**: `k3s.service.env` is always written, before the
  first start. It carries `K3S_CONFIG_FILE`, which a custom `k3s_config_dir`
  needs even without `k3s_environment_vars`.
- **k3s joining servers** are checked for server URL and token like agents,
  instead of failing later at k3s startup.
- **k3s killall script**: `/usr/local/bin/k3s-killall.sh` is now deployed
  (`k3s_create_killall_script`), and no longer aborts on `set -e` when no
  containerd shims run.
- **k3s first start**: the pending restart starts k3s once instead of
  start-then-restart during the datastore bootstrap.

- **helm**, **fleet**, **tailscale**: `kubernetes.core` is now a collection
  dependency in `galaxy.yml`; the three roles call its modules but a plain
  `ansible-galaxy collection install arillso.container` did not pull it.
- **tailscale**: a `loadbalancer` ingress service without `selector` no longer
  fails at templating; the field is omitted.
- **tailscale**: `ports` is only required for `type: loadbalancer`. An
  `ingress` entry instead requires `default_backend` or `rules`, which the
  Kubernetes API needs for an Ingress.
- **tailscale**: egress services must set exactly one of `fqdn` or `ip`,
  enforced in `argument_specs.yml`.
- **tailscale**: with `tailscale_state: absent`, ProxyGroups are removed after
  the Services and Ingresses that reference them. Every delete waits up to the
  new `tailscale_wait_timeout` (default `120`) for the operator to release the
  resource, so `absent` now needs a running operator.
- **tailscale**: `--tags tailscale-namespace` now reaches the namespace task.
  Namespaces are created once per unique namespace in a new `namespaces.yml`.
- **tailscale**: ProxyGroup is a cluster-scoped CRD. The role no longer sets
  `metadata.namespace` on it and no longer creates a namespace for it.

### Deprecated

- **tailscale**: `tailscale_proxygroups[].namespace` is ignored and will be
  removed in the next major release. The role prints a deprecation notice
  when it is set.

### Changed

- **BREAKING — docker_login no longer escalates privileges**: the login task
  no longer sets `become: true`, and `no_log` now follows
  `docker_login_debug` (hidden by default; enable debug to see login
  errors). **Upgrade note:** the task now connects to the Docker socket as the
  user it runs as, so a user that is neither root nor in the `docker` group
  fails with a permission error on `/var/run/docker.sock`; the credentials land
  in that user's config. Set `become: true` on the play or role to keep the
  previous behavior and keep writing to `/root/.docker/config.json`.
- **docker_login**: `docker_login_docker_host` defaults to
  `unix:///var/run/docker.sock` (three slashes, the module default).

- **docker**: the prune timer runs daily with `until=24h` instead of every 5
  minutes with `until=1h`. The new `docker_prune_enabled` (default `true`)
  stops the timers and removes the prune units. **Upgrade note:** stopped containers, unused
  networks and images now survive up to 24h instead of 1h.
- **docker**: `docker_daemon` in `argument_specs.yml` no longer lists fixed
  sub-options. Any `daemon.json` key is accepted; before, keys such as
  `metrics-addr` or `proxies` failed validation, and the listed
  `disable-legacy-registry` made dockerd refuse to start. The rendered
  `daemon.json` is now checked with `dockerd --validate` before it is written.

- **docker_compose_v2**: `docker_compose_v2_state` documents and accepts all
  module states (`present`, `stopped`, `restarted`, `absent`).
  `docker_compose_v2_stopped` and `docker_compose_v2_restarted` are removed;
  they were never passed to the module. Use the state instead.
- **docker_compose_v2**: `docker_compose_v2_debug`, `docker_compose_v2_nocache`,
  `docker_compose_v2_hostname_check` and `docker_compose_v2_ssl_version` are
  removed; the module has no such options and they had no effect.
  `docker_compose_v2_ca_cert` is deprecated and now used as fallback for
  `docker_compose_v2_ca_path`; before it had no effect.
- **docker_compose_v2**: **Upgrade note:** `docker_compose_v2_remove_images`
  no longer defaults to `all`. Unset, `state: absent` removes no images, as
  the module does by default. Set it to `all` to keep the old behaviour.
- **docker_compose_v2**: `argument_specs.yml` lists the valid choices for
  `pull`, `recreate`, `remove_images`, `build` and `state`, and the `pull`
  default `policy`.

- **helm**: The `helm_repositories` default in `argument_specs.yml` now lists
  the seven repositories that `defaults/main.yml` sets.
- **helm**: `tasks/main.yml` only dispatches; the dependency installation moved
  to `tasks/dependencies.yml`.

- **k3s kubeconfig permissions apply to the user kubeconfig.**
  `k3s_kubeconfig_mode`/`_owner`/`_group` now target
  `/etc/rancher/k3s/k3s.yaml` (or `k3s_write_kubeconfig`) instead of
  `server/cred/admin.kubeconfig`. `k3s_kubeconfig_mode` defaults to
  `k3s_write_kubeconfig_mode`, else `0600`; a `k3s_kubeconfig_mode` other
  than `0600` is also written as `write-kubeconfig-mode`, so k3s keeps it on
  restart.
- **k3s-selinux from the signed Rancher repository.** The RPM is installed
  from `rpm.rancher.io` with GPG checking instead of a pinned `1.4-1` URL with
  `disable_gpg_check`, and install failures are no longer swallowed. Without a
  reachable repository the role reports a warning and skips the package.

- **tailscale**: `meta/main.yml` lists `GenericLinux` instead of a host OS
  matrix; the README lists the actual requirements (operator with CRDs,
  kubeconfig, Python `kubernetes`, `kubernetes.core`).
- **tailscale**: the Molecule scenario also applies a LoadBalancer and an
  egress Service and verifies both.
- Molecule test image `nginx:alpine` is now pinned as `nginx:1.31.8-alpine` in
  the `k3s` and `docker_compose_v2` scenarios. On the floating `alpine` tag
  Renovate only proposed digest updates, which have no release timestamp and
  skipped the release-age cooldown; a version tag gets version updates with a
  timestamp. The `molecule-image` Renovate manager now also matches the
  `--image=` form, so the k3s smoke-test pin, which had drifted to an older
  digest, is tracked as well.
- **fleet**: namespaces for all Fleet resources are created in the new
  `namespaces.yml`, which runs first. The tasks are tagged `always` and
  `fleet-namespace`, so `--tags`/`--skip-tags` of a topic can no longer drop a
  namespace another topic writes into; `--skip-tags fleet-namespace` skips
  them. The `gitrepos`, `bundles`, `clusters` and `registration_tokens` entry
  points no longer create the namespace; it must exist when using
  `tasks_from`.
- **fleet**: `fleet_kubeconfig_path` (default `/etc/rancher/k3s/k3s.yaml`) is
  declared in defaults and argument specs. `fleet_resource_timeout` now sets
  the Cluster readiness wait.
- **fleet**: **Upgrade note:** a Bundle `helm` block no longer defaults
  `releaseName` to the Bundle name and `maxHistory` to 5; unset, Fleet's own
  defaults apply. Set `release_name` and `max_history` to keep the old values.
- **docs**: the README states Python >= 3.12 on the control node (was 3.9) and
  that fleet and tailscale need the Python `kubernetes` client on the target.
  Contributors run Molecule with qemu/KVM instead of Docker; see
  `docs/testing.md`.

### Removed

- **fleet**: `fleet_validate_manifests`, `fleet_dry_run` and
  `fleet_secret_timeout` (never used; use check mode instead of
  `fleet_dry_run`). The GitRepo options `target_customizations` and
  `disable_dependency_update` and the workspace options `display_name` and
  `description` are no longer accepted; none of them is a field of the
  respective API object and none had an effect.

- **BREAKING — docker_login**: `docker_login_ssl_version`. community.docker
  removed `ssl_version` in 4.0.0, so from that release on setting it failed
  with "Unsupported parameters". On community.docker 3.x the variable is now
  ignored.

- **helm**: `helm_validation_enabled`, which had no effect.
- **helm**: The repository reachability check, whose result was never evaluated.

- **k3s: unused `k3s_channel` and `k3s_symlink_force`** were never read by
  any task or template.

## [2.2.0] - 2026-11-04

### Added

- **k3s kubelet configuration drop-in**: the new `k3s_kubelet_config`
  (dict, default `{}`) sets KubeletConfiguration fields that have no kubelet
  CLI flag, such as `imageMaximumGCAge`. A non-empty dict is written to
  `{{ k3s_data_dir }}/agent/etc/kubelet.conf.d/50-ansible.conf`, an empty dict
  removes the file; both paths restart k3s through the `Restart k3s` handler.
  Applies to servers and agents. **Upgrade note:** the role now owns
  `50-ansible.conf`. With the default `{}`, a file at that path written by a
  playbook or by hand is removed and k3s restarts; move its fields into
  `k3s_kubelet_config` before upgrading.
- **`k3s_kubelet_args` declared**: the variable was already rendered as
  `kubelet-arg` behind an `is defined` guard and now exists in
  `roles/k3s/defaults/main.yml` and `roles/k3s/meta/argument_specs.yml`
  (default `[]`, same behaviour as unset). Its description notes that only
  real kubelet CLI flags belong there; an unknown flag makes the kubelet abort.

### Changed

- **k3s**: the default `k3s_version` moves from `v1.37.0+k3s1` to
  `v1.37.1+k3s1`. Hosts that leave it unset are upgraded on the next run.
- **docker_compose_v2**: the default `docker_compose_v2_version` moves from
  `5.5.1` to `5.6.1`.
- **deps**: Python development dependencies, molecule image tags and the
  `arillso/.github` reusable workflow pins were updated by Renovate.

## [2.1.0] - 2026-09-20

### Added

- **k3s local storage and Helm controller toggles declared**:
  `k3s_disable_local_storage` (`false`) and `k3s_disable_helm_controller`
  (`false`) now exist in `roles/k3s/defaults/main.yml` and
  `roles/k3s/meta/argument_specs.yml`. Both were already rendered by
  `roles/k3s/templates/etc/rancher/k3s/server-config.yaml.j2` (lines
  193 and 199) behind an `is defined` guard, so a typo in either name silently
  disabled nothing instead of failing. The defaults match the previous
  effective behaviour: with no value set, the guard did not fire. See the
  matching fix below — before it, `k3s_disable_helm_controller` rendered into
  a field k3s ignores.

### Fixed

- **The k3s controller toggles now render as their own flags**:
  `k3s_disable_helm_controller`, `k3s_disable_cloud_controller` and
  `k3s_disable_network_policy` were appended to the `disable:` list in
  `roles/k3s/templates/etc/rancher/k3s/server-config.yaml.j2`. That list only
  accepts packaged components (`traefik`, `servicelb`, `metrics-server`,
  `local-storage`); k3s takes these three through `disable-helm-controller`,
  `disable-cloud-controller` and `disable-network-policy` instead. k3s ignores
  the unknown list entries without warning, so setting any of the three
  appeared to work while the component kept running. `disable-network-policy`
  was additionally already emitted correctly higher up in the same template,
  so that toggle rendered twice, once in the wrong place. The k3s molecule
  scenario now sets `k3s_disable_helm_controller` and asserts in `verify.yml`
  that it lands as a dedicated key and that no controller name reaches the
  `disable:` list.
- **PEP 668 no longer breaks the helm role on Debian/Ubuntu**: the Kubernetes
  Python client in `roles/helm/tasks/main.yml` now comes from the
  distribution (`python3-kubernetes`, `python3-oauthlib`) on interpreters that
  carry an `EXTERNALLY-MANAGED` marker, and from PyPI everywhere else. Since
  Python 3.11 such interpreters refuse a system-wide `pip install`, so the
  previous task aborted with `error: externally-managed-environment` and took
  the whole run with it. The branch keys on the marker rather than on the
  package manager so that the older advertised platforms (bullseye, bookworm,
  jammy) keep the PyPI path: they predate PEP 668 and ship
  `python3-kubernetes`/`python3-oauthlib` below the floors that
  `kubernetes.core >= 2.4.0` and `SIGNATURE_RSA` require.
- **The helm scenario now tests the platform that can fail**: the molecule
  platform moved from `helm-ubuntu-22.04` (jammy, Python 3.10) to
  `helm-ubuntu-24.04` (noble). Jammy predates PEP 668, so the scenario could
  not have caught the bug above. `verify.yml` additionally asserts that both
  branches land an importable kubernetes client and an oauthlib of at least
  3.2.0, the version that carries `SIGNATURE_RSA`.

### Changed

- **CI now runs on Python 3.14**: the nine `python_version` inputs in
  `.github/workflows/pull-request.yml` and `.github/workflows/merge.yml` moved
  from `3.13` to `3.14`, matching `.python-version`. The accompanying bump of
  the `arillso/.github` reusable workflows was the prerequisite: the previous
  reusable pinned the sanity job to Python 3.12 for `stable-2.20` and `devel`
  and ignored the caller's `python_version`, so raising the input alone would
  have had no effect.
- **Reusable workflow references moved to `2026-09-19`**: all 18 calls to
  `arillso/.github` across the four workflow files, plus the
  `renovate-ansible` preset in `.github/renovate.json`, advanced from
  `2026-08-16` through the Renovate series to `2026-09-19`.

### Dependencies

- `k3s_version` from `v1.36.3+k3s1` to `v1.37.0+k3s1`.
- `docker_compose_v2_version` from `5.4.0` to `5.5.1`.
- Helm from `4.2.4` to `4.3.0` in the fleet and tailscale molecule prepare
  playbooks.
- `ruff` from `>=0.16.3` to `>=0.16.8` in `requirements.txt`.
- `nginx:alpine` digest updated in the `docker_compose_v2` molecule scenario.

## [2.0.0] - 2026-08-16

### Removed

- **Five unused helm variables**: `helm_target_groups`, `helm_target_host`,
  `helm_kubectl_context`, `helm_validation_timeout` and `helm_log_level` are
  gone from `roles/helm/defaults/main.yml` and
  `roles/helm/meta/argument_specs.yml`. No task file in the role ever read
  them, so setting them changed nothing and produced no warning.
  `helm_target_groups` and `helm_target_host` were especially misleading: they
  suggested the role filters its own target hosts, which it does not — host
  selection belongs in the play (`hosts:`). Validation behaviour is unaffected:
  `helm_validation_retries` and `helm_validation_delay` are read by
  `roles/helm/tasks/charts.yml`, `helm_validation_enabled` by
  `roles/helm/tasks/prerequisites.yml`, and together they cover the validation
  flow.

### Added

- **`apt_version_pin` filter plugin**: resolves a version prefix to the full
  version string apt reports, replacing four hand-rolled Jinja regex copies in
  the docker and `docker_compose_v2` roles. Documented in
  `plugins/filter/DOCUMENTATION.yml` and covered by
  `tests/unit/plugins/filter/test_apt_filters.py`.

- **Configurable fleet bundle readiness wait**: `fleet_bundle_wait` (`true`)
  and `fleet_bundle_wait_timeout` (`300`) in `roles/fleet/defaults/main.yml`,
  both overridable per bundle via `wait` / `wait_timeout` on the item and
  declared in `meta/argument_specs.yml`. The "Manage Fleet Bundles" task
  previously applied each bundle with a hardcoded wait for `Ready`, so a serial
  loop over many bundles stacked up the 300s timeout per item. Stable bundles
  can now be applied fire-and-forget and let Fleet reconcile them
  asynchronously; the registered result shape is unchanged.

- **k3s container log rotation defaults**: `k3s_container_log_max_size`
  (`10Mi`) and `k3s_container_log_max_files` (`5`) now have defaults in
  `defaults/main.yml` and entries in `meta/argument_specs.yml`. Both were
  previously only read by an `is defined` guard in the agent config template,
  so out of the box kubelet never received `container-log-max-size` /
  `container-log-max-files` and container logs grew unbounded. The guards stay
  in place, so setting `k3s_container_log_max_size` to `""` or
  `k3s_container_log_max_files` to `0` still omits the respective flag.

- **k3s hardening variables**: eight new variables defined in both
  `defaults/main.yml` and `meta/argument_specs.yml` —
  `k3s_secrets_encryption`, `k3s_protect_kernel_defaults`,
  `k3s_audit_log_enabled`, `k3s_audit_log_maxage`, `k3s_anonymous_auth`,
  `k3s_node_restriction`, `k3s_kubelet_read_only_port_disabled`,
  `k3s_audit_log_level` and `k3s_pod_security_admission_profile`. All are gated
  by `k3s_security_hardening`, which previously only covered SELinux/AppArmor.
- **k3s audit policy**: renders `audit-policy.yaml` and passes
  `audit-policy-file` to the kube-apiserver when audit logging is enabled.
  Without a policy file the apiserver matches no events and the audit log stays
  empty. Drops high-volume node/proxy and health-endpoint traffic, caps secrets
  and configmaps at `Metadata`, and logs everything else at
  `k3s_audit_log_level`.
- **k3s Pod Security Admission**: optional cluster-wide default profile via
  `k3s_pod_security_admission_profile` (empty by default, so no behaviour
  change). Renders `psa-config.yaml` with `kube-system` exempt and wires it as
  `admission-control-config-file`.
- **k3s molecule hardening assertions**: `verify.yml` checks the rendered
  config for the hardening flags, `k3s secrets-encrypt status` for `Enabled`,
  the credential directory for `0700`, and that a user-supplied
  `kube-apiserver-arg` survives the hardening merge.
- **Molecule coverage** for the five previously-untested roles, each with a
  `default` scenario under `roles/<role>/molecule/default/` and a matching
  `molecule-<role>` job wired into `pull-request.yml` (qemu/KVM driver,
  Ubuntu 22.04 cloud image, pinned to `ci-ansible-molecule.yml@2026-06-18`).
- **docker_login** molecule — full converge: a `prepare.yml` installs Docker via
  the `docker` role and starts a throwaway local `registry:2` container,
  converge logs into `localhost:5000`, and verify asserts the registry appears
  under `auths` in the Docker client config.
- **docker_compose_v2** molecule — full converge: `prepare.yml` installs Docker,
  converge deploys a minimal `nginx` compose project, and verify asserts the
  compose plugin, the rendered project file, the systemd unit and a running
  container.
- **helm**, **fleet**, **tailscale** molecule — full converge against an
  ephemeral k3s cluster. Each scenario gained a `prepare.yml` that installs
  `arillso.container.k3s` in the same QEMU VM and adds whatever upstream
  controller the role needs, so `converge`, `idempotence` and `verify` are now
  part of the `test_sequence`. No external cluster and no repository secret is
  involved, which keeps the jobs working on fork pull requests. These scenarios
  assert that the roles emit schema-valid resources the API accepts; they do not
  assert that the upstream controllers act on them.
- **helm** molecule exercises the whole deployment chain: the role applies a
  HelmChart CR, the k3s Helm controller turns it into an install Job, and verify
  asserts the CR, the completed Job and the running Pod.
- **fleet** molecule installs standalone Fleet (`fleet-crd`, then `fleet`) and
  asserts that the GitRepo and Bundle CRs the role emits are accepted by the
  `fleet.cattle.io` API with the expected spec and labels. Workspaces
  (Rancher-only `management.cattle.io/v3`), registration tokens (the controller
  rotates the secret) and clusters (need a second cluster's kubeconfig) stay out
  of the fixture.
- **tailscale** molecule installs the operator chart with dummy OAuth
  credentials and without waiting for the Pod, which registers the
  `tailscale.com` CRDs without a real tailnet, then asserts the ProxyGroup the
  role creates.

### Fixed

- **docker version pin never matched on the Debian family**: apt matches an `=`
  pin against the full version string and does not expand globs in it, so the
  shipped `docker_version` default (`docker-ce=28.5.2`) was unusable on Debian
  and Ubuntu — apt reports the version with an epoch and a distro release
  suffix. `install_docker_debian.yml` and `install_docker_ubuntu.yml` now
  resolve the full version string on the host before pinning. Every existing
  docker scenario blanked `docker_version`, so the shipped default had never
  been exercised; a new `pinned` molecule scenario runs the role without that
  override and asserts the installed server version equals the pin.

- **docker_compose_v2 pin was built in one form for three package managers**:
  apt needed the full version string it never got, and dnf does not know the
  `pkg=version` syntax at all, so every pinned run failed on a role that
  advertises Debian, Ubuntu and EL 9. The pin form now lives in
  per-distribution `vars/` files, and the apt string is resolved on the host
  through the new `apt_version_pin` filter.

- **helm applied charts to only one host per play**: `charts.yml`,
  `prerequisites.yml` and `repositories.yml` carried `run_once`, but each host
  the role targets is its own k3s cluster, so the HelmChart CRs reached a single
  host and left the other clusters empty. Removing `run_once` also unmasks the
  kubeconfig autodetection, which promised the first existing candidate but let
  the loop overwrite it down to the last; it now selects the first match in one
  pass.

- **`helm_kubeconfig_path` was undocumented and unvalidated**: the role read it
  in 13 task lines, including as `kubeconfig` for every `kubernetes.core` call,
  but declared it in neither `defaults/main.yml` nor `meta/argument_specs.yml`.
  Both now declare it. The default stays empty, since `prerequisites.yml` only
  autodetects the path while the value is unset or empty.

- **lefthook could not lint without Galaxy access**: the `ansible-lint` hook
  resolved the collections declared in the molecule requirements against
  `galaxy.ansible.com`, so a machine without Galaxy egress could not commit any
  file under the hook's glob and had to reach for `--no-verify`, which drops the
  gitleaks hook too. The hook now lints offline.

- **Renovate could not refresh the pinned nginx digest**: the `image:` lines in
  `roles/docker_compose_v2/molecule/default/converge.yml` and `verify.yml`
  carried a `# renovate: datasource=docker depName=nginx` comment, which the
  comment manager from the shared `renovate-base` preset read as
  `currentValue: nginx:alpine`. The resulting request for the
  `library/nginx:nginx:alpine` manifest returned `400 DIGEST_INVALID` and every
  Renovate run reported "Could not determine new digest for update" as a
  repository problem, leaving the digest frozen. The comments are gone and
  `.github/renovate.json` gained a `customManager` that parses the `image:`
  line itself, so `depName` is `nginx`, `currentValue` is `alpine` and the
  digest updates again. The match requires an `@sha256:` suffix, which keeps
  tag-only test images such as `registry:2` in `docker_login` untracked, while
  the tag itself is optional so a digest-only pin (`image: nginx@sha256:…`) is
  still tracked rather than silently frozen. Excluding `/` from the tag keeps a
  port-qualified registry (`registry.example.com:5000/nginx`) inside `depName`
  instead of splitting it at the port.

- **k3s AppArmor profile survived being disabled**: setting
  `k3s_apparmor_profile` to `false` only stopped
  `roles/k3s/tasks/security.yml` from writing `/etc/apparmor.d/k3s`; a copy
  left from an earlier run stayed on disk and was reloaded by
  `apparmor.service` on every boot, so turning the variable off never took
  effect on hosts that once had it on. The role now mirrors the cri-containerd
  disable path — it unloads the profile with `apparmor_parser -R`, removes the
  file and clears a hand-placed `/etc/apparmor.d/disable/k3s` symlink. With the
  profile still loaded, container processes ran under stacked child profiles,
  so `kubectl exec` failed with an AppArmor `operation not permitted` error and
  pods hung in Terminating with `FailedKillPod`. The load task also read
  `k3s_apparmor_profile | default(true)` where the deploy task read
  `default(false)`; both now use `default(false)`.

- **k3s server nodes ignored container log rotation**: the
  `container-log-max-size` and `container-log-max-files` kubelet args were only
  built by `agent-config.yaml.j2`, so a server node never rotated container
  logs even with the variables set. `server-config.yaml.j2` now builds the same
  two args, and `molecule/default/verify.yml` asserts both reach the rendered
  config.

- **k3s server config template used the pre-migration fact spelling**: the
  `ansible_facts` migration left
  `templates/etc/rancher/k3s/server-config.yaml.j2` on `ansible_local.k3s`,
  while the sister template `agent-config.yaml.j2` in the same role had already
  moved to `ansible_facts['ansible_local']['k3s']`. Both templates read the same
  fact in two different spellings. No behaviour change: `ansible_local` is
  exempt from the `INJECT_FACTS_AS_VARS` deprecation and is always promoted to
  the top level, so the old spelling still resolved. A sweep for
  `ansible_local.` across `roles/` confirms this was the last remaining
  occurrence.

- **k3s environment variables were never rendered**: `k3s_environment_vars` was
  fully wired — documented in `defaults/main.yml`, declared as a `dict` in
  `meta/argument_specs.yml`, consumed by
  `templates/etc/systemd/system/k3s.service.env.j2` and loaded by the unit via
  `EnvironmentFile=` — but the task that renders the file was commented out in
  `roles/k3s/tasks/utilities.yml`. Setting `HTTP_PROXY`/`HTTPS_PROXY`, the
  documented use case, produced no error and no file: the leading `-` in
  `EnvironmentFile=-` makes systemd treat the missing file as fine, so k3s ran
  without proxy settings and failed image pulls silently. The task is active
  again and notifies `Restart k3s` instead of the stale lowercase handler name
  `restart k3s`, which no longer exists. Because `utilities.yml` is included
  after the role has already flushed its handlers and waited for the API server,
  the task flushes handlers itself and waits for the server to come back, so a
  following play never meets a restarting cluster. `verify.yml` asserts the file
  is rendered `0600` and carries the value set through `k3s_environment_vars`,
  matching it with `grep` instead of reading the file into a variable.
- **k3s environment file broke idempotence**: the environment template rendered
  `K3S_TOKEN` whenever `k3s_token` was set. On a fresh node the variable is
  empty during the first run and only read back once the datastore exists, so
  the line appeared on the second run and rewrote the file every time. The
  template no longer renders the token; `server-config.yaml.j2` already writes
  it into `config.yaml`, which the unit loads through `K3S_CONFIG_FILE`, so the
  join credential now lives in one file instead of two. `verify.yml` asserts the
  environment file carries no `K3S_TOKEN=` line.
- **fleet GitRepo and Bundle sent empty values for unset options**: both tasks
  sent every optional field with an empty default (`''`, `[]`, `false`) instead
  of omitting it, and patched instead of applying. The API drops empty values
  and writes its own defaults (such as `spec.targetCustomizationMode`), so the
  applied object never matched the stored one. Optional fields are now omitted
  when unset and both tasks use `apply: true`, which compares against the
  fields the role owns. This narrows the diff but does not make the applies
  idempotent yet — a second run still bumps the resource's `generation`, so the
  fleet molecule scenario runs without the `idempotence` step for now.
- **fleet Bundle sent fields the API rejects**: `spec.helm.timeout`,
  `spec.helm.timeoutForceDelete` and `spec.yodaMode` are not part of the Fleet
  Bundle schema and were discarded with an `unknown field` warning on every
  apply. All three are removed from the task and from `argument_specs.yml`.
- **k3s secrets encryption was silently off**: `server-config.yaml.j2`
  referenced `k3s_secrets_encryption`, `k3s_protect_kernel_defaults` and
  `k3s_audit_log_enabled`, but none of them were defined in `defaults/main.yml`
  or `argument_specs.yml`. Every default deployment therefore ran without
  secrets encryption while `k3s_security_hardening: true` suggested otherwise.
- **k3s dead permission tasks**: the kubeconfig, token-file and credential
  directory permission tasks were commented out, making `k3s_kubeconfig_mode`,
  `k3s_kubeconfig_owner` and `k3s_kubeconfig_group` dead configuration. All
  three are restored with a `stat` pre-check, since `security.yml` runs before
  the installation. The orphaned `stat` on the credential directory has its
  consumer back.
- **k3s bash completion never ran**: both completion tasks in
  `roles/k3s/tasks/utilities.yml` were gated on `k3s_completion_test`, a
  variable that was never registered anywhere in the collection, so the
  condition was always false and the tasks were silently skipped on every run
  despite `k3s_create_bash_completion` defaulting to `true`. The completion
  output is now generated by a dedicated probe task per binary and written with
  `ansible.builtin.copy`, which replaces the `changed_when: true` shell
  redirects and reports `changed` only when the file content actually differs.
  `verify.yml` asserts that both completion files exist and are non-empty.
- **k3s dead security blocks removed**: the commented-out audit-policy task
  referenced `templates/etc/kubernetes/audit-policy.yaml.j2`, which does not
  exist in the repository, and the commented-out debug summary duplicated the
  active debug task in the same file.
- **k3s `cluster-init` drift on re-runs**: the first server rewrote
  `config.yaml` and restarted k3s on every run after the first. `cluster-init`
  was derived from `k3s_server_init`, which follows `should_init` and requires
  the datastore to be absent — so the flag was written on the initial run and
  dropped on every later one. `cluster-init` is a bootstrap flag that k3s only
  evaluates while creating the datastore, so it is now kept for as long as this
  node runs the cluster. Secondary servers and agents keep writing `server:` as
  before.
- **fleet async applies could never run**: `bundles.yml` and `clusters.yml`
  fired the Bundle and Cluster applies with `async`/`poll: 0`, but
  `kubernetes.core.k8s` ships an action plugin wrapper that never opts into
  async, so `ActionBase.run()` rejects the task before the module executes
  ("This action (kubernetes.core.k8s) does not support async"). Only
  `check_mode` ever reached the synchronous fallback, so a real run failed
  outright. Both resources now apply synchronously; the `fleet_async_enabled`,
  `fleet_async_timeout`, `fleet_async_retries` and `fleet_async_delay`
  variables are gone with the path they configured.
- **fleet sent `keepFailHistory` as an integer**: the Bundle spec rendered
  `spec.correctDrift.keepFailHistory` through `| int` and the argument spec
  declared it `int` ("Number of failed attempts to keep"), but the Fleet CRD
  types it as a boolean, so the API rejected every Bundle carrying a
  `correct_drift` block with a 422. Both now use `bool`.
- **fleet applied Bundles and one namespace without a kubeconfig**: the Bundle
  apply and the ClusterRegistrationToken namespace task omitted the
  `kubeconfig` parameter every other task in the role passes, so they fell back
  to the module default and failed with "Could not create API client: Invalid
  kube-config file" wherever the k3s kubeconfig is not the ambient default.
- **fleet Bundle targets ignored the documented spelling**: `bundles.yml`
  passed `targets` to the API verbatim while the argument spec documents (and
  validates) snake_case keys, so a spec-conformant `cluster_selector` reached
  the API unconverted and a working `clusterSelector` failed validation.
  Bundles now run targets through `fleet_transform_targets`, the same filter
  `gitrepos.yml` already used.
- **helm chart deploys are excluded from the idempotence check**: the k3s Helm
  controller owns the HelmChart it reconciles and writes back to the spec, so
  the applied resource never matches and the task reports `changed` on every
  run. The molecule scenario skips it via `molecule-idempotence-notest` rather
  than masking the result with `changed_when: false`.
- **helm role failed on a host with an empty apt cache**: the `packages` entry
  point of `arillso.system.packages` never refreshes the package cache and its
  install task pins `update_cache: false`, so `python3-kubernetes` was reported
  as unavailable on a freshly provisioned host. The role now refreshes the apt
  cache before installing its Python dependency.
- **k3s config drift on re-runs**: a server rewrote `config.yaml` and restarted
  k3s on every run after the first. On the initial run the cluster database does
  not exist yet, so the role initialises the cluster and `k3s_token` stays empty
  — the rendered config carries no `token`. From the second run on, the token
  file exists, the role reads it back and writes it into the config, which
  changes the file and notifies `Restart k3s`. A token read from the node's own
  `server/node-token` is redundant in `config.yaml` and is now left out of the
  server config. A token fetched from another host stays in place, so secondary
  servers and agents can still join.
- **docker_compose_v2 molecule idempotence**: the `default` scenario failed on
  the launch task with `Idempotence test failed`. `nginx:alpine` is an OCI image
  index with 16 manifests, and compose stores the resolved image ID in the
  container's `com.docker.compose.image` label. Once the tag resolved to a
  different ID than the stored one, compose recreated the container on every
  run — the config hash still matched on both sides, so only the image label
  differed. The converge image is now pinned by digest.
- **Secret masking**: tasks that read, render or transport credentials ran
  without `no_log: true`, so the values were printed with `-v` or in the task
  result. The k3s cluster join token (`slurp` + `set_fact` in
  `roles/k3s/tasks/main.yml`), the k3s config and registries templates, the
  Fleet GitRepo auth secret and the Fleet `ClusterRegistrationToken` lookup,
  and the `docker_login` registry login are now all masked. The `k3s_token`
  and `docker_login_password` options in `argument_specs.yml` carry `no_log`
  as well, matching the already-masked `k3s_etcd_s3_*` keys.
- **fleet argument_specs**: the main entry point used six separate `<<:` merge
  keys in one mapping, which `ruamel.yaml` (used by ansible-lint) rejects as
  duplicate keys. Consolidated into a single YAML 1.1 list-form merge
  (`<<: [*a, *b, ...]`); the merged result is byte-for-key identical.
- **omit defaults**: `docker_login` and `fleet` declared optional parameters
  with a string `default: "{{ omit }}"`, which fails argument-spec validation on
  Ansible 2.18+ for non-string types. Removed the string-omit defaults; the
  `docker_login` tasks now resolve those values with `| default(omit)`.

- **docker role**: the Docker prune service/timer setup called
  `arillso.system.systemd_unit`, a role that no longer exists in
  `arillso.system` (replaced by the `systemd` role with a `systemd_units`
  list interface), so the role failed with "role
  'arillso.system.systemd_unit' was not found". Rewrite the prune units in
  the `systemd_units` format and call `arillso.system.systemd`.
- **docker role**: add the missing `log-opts` option to the `docker_daemon`
  argument spec. `log-opts` is a valid `daemon.json` key but was absent from
  the spec, so passing it (e.g. log rotation `max-size`/`max-file`) failed
  argument validation.
- **docker role — hardening and merge documentation**: new `## Hardening`
  section in the role README covering the `no-new-privileges` opt-out and the
  `userns-remap` opt-in with its costs, plus a Quick Start that explains the
  merge semantics. The log-rotation troubleshooting entry now states that
  `max-size`/`max-file` are `json-file` options and are ignored under the
  default `journald` driver, which limits size via `SystemMaxUse` instead.
- **docker role — merge coverage in tests**: the molecule `verify.yml` asserts
  that role defaults survive a user-provided `docker_daemon` and that nested
  `log-opts` merge per sub-key; the integration target asserts the pure
  default path, which no test previously covered.

### Changed

- **Role-internal registers now carry a role prefix**: every register in
  `roles/helm` and `roles/k3s` was renamed to `_<role>_<name>`, so
  role-internal state no longer leaks into the play namespace. This covers
  both the 12 registers that carried no role prefix at all (`cluster_token`,
  `kubeconfig_check`, `facts_check` → `_k3s_cluster_token`,
  `_helm_kubeconfig_check`, `_k3s_facts_check`) and the 16 that already had
  one but no leading underscore (`helm_repo_check`, `k3s_release_checksum`,
  `k3s_selinux_restorecon` → `_helm_repo_check`, `_k3s_release_checksum`,
  `_k3s_selinux_restorecon`). The second group was already lint-clean;
  renaming it keeps a single style inside the two roles. The molecule verify
  playbooks for `docker` and `k3s` use the plain `<role>_<name>` form, since
  play-level variables are not role-internal. `k3s_token`, `k3s_token_file`
  and `k3s_token_source` are the role interface and are unchanged.
- **`ansible-lint` runs the production profile**: `.ansible-lint` gains
  `profile: production` and `strict: true`, and drops
  `var-naming[no-role-prefix]` from `skip_list`, which turns the prefix
  convention into an enforced rule. `package-latest` stays skipped.
- **Unified the declared Ansible floor at `2.18`**: the collection declared its
  minimum Ansible version in nine places with three different values. Galaxy
  already enforces `requires_ansible: ">=2.18.0"` from `meta/runtime.yml` at
  install time, while `README.md` promised `>= 2.15` and the `helm`/`fleet`
  roles claimed `2.9`. `README.md` now states `>= 2.18` and all seven role
  `min_ansible_version` values are `"2.18"`. For README readers this is a
  documented tightening, even though Galaxy has been enforcing it all along.
  `2.9` was unsupportable regardless, since the `community.docker` dependency
  declared in `galaxy.yml` requires `>=3.4.11`, which does not run on it.
- **BREAKING — the fleet async variables are gone**: `fleet_async_enabled`,
  `fleet_async_timeout`, `fleet_async_retries` and `fleet_async_delay` are
  removed. They configured an async apply path that Ansible refuses to run for
  `kubernetes.core.k8s`, so setting them never had the documented effect.
  Playbooks passing them need to drop the variables; Bundle and Cluster applies
  now always run synchronously.
- **BREAKING — k3s hardening now applies by default**: `k3s_secrets_encryption`,
  `k3s_anonymous_auth`, `k3s_node_restriction` and
  `k3s_kubelet_read_only_port_disabled` take effect on existing clusters running
  default variables. Secrets encryption restarts K3s (no data loss);
  `anonymous-auth=false` breaks anonymous health probes; `NodeRestriction`
  breaks node credentials modifying foreign node objects; `read-only-port=0`
  breaks collectors on kubelet port 10255. Set `k3s_security_hardening: false`
  to keep the previous behaviour.
- **k3s apiserver and kubelet args merge instead of overwrite**:
  `k3s_kube_apiserver_args` and `k3s_kubelet_args` previously replaced the
  argument list wholesale, leaving no room for role-managed hardening flags.
  They are now appended after the hardening args, so a user-supplied duplicate
  still wins (K3s keeps the last occurrence of a repeated flag).
- **docker role — daemon config is now merged, not replaced** (BREAKING).
  `/etc/docker/daemon.json` is rendered from the new `docker_daemon_base`
  (role defaults) recursively merged with `docker_daemon` (user config,
  now defaulting to `{}`). Previously the template rendered `docker_daemon`
  alone, so any playbook setting it silently dropped the role defaults
  `log-driver: journald` and `live-restore: true`. Existing playbooks keep
  working and additionally inherit the defaults; to drop a base key instead
  of overriding it, replace `docker_daemon_base`. The per-key `default:`
  entries for `log-driver` and `live-restore` were removed from the
  `docker_daemon` argument spec, since argument validation would otherwise
  inject them into the user dict and defeat the merge.
- **docker role — `no-new-privileges: true` is now a default** (BREAKING).
  Set in `docker_daemon_base`, so new containers can no longer gain
  privileges via setuid/setgid binaries. Images relying on them (e.g. `sudo`,
  some `ping` builds) will break. Opt out with
  `docker_daemon: {no-new-privileges: false}`. `userns-remap` deliberately
  stays opt-in; see the role README for its costs.
- **Deprecated syntax**: replace top-level `ansible_*` fact references with
  `ansible_facts['...']` across the docker, k3s and helm roles (and their
  `defaults`/`argument_specs`), and migrate the docker Debian/Ubuntu
  repository tasks from the deprecated `ansible.builtin.apt_repository` to
  `ansible.builtin.deb822_repository`. Removes the `INJECT_FACTS_AS_VARS`
  (core 2.24) and `apt_repository` (core 2.25) deprecation warnings. The
  docker role now installs `python3-debian` (required by
  `deb822_repository`) and removes any legacy `docker.list` left by earlier
  role versions to avoid a duplicate apt source. A follow-up pass covers the
  references the first migration missed: the `hostvars[...]['ansible_*']`
  lookups in `install_docker_redhat.yml` and the k3s server-URL fallbacks,
  `ansible_local.k3s` → `ansible_facts['ansible_local']['k3s']` on the k3s
  cluster-init path and in the agent config template, plus
  `ansible_swaptotal_mb` and the molecule/integration references. Custom facts
  keep their `ansible_local` key inside `ansible_facts`, unlike the built-in
  facts that drop the `ansible_` prefix there.
- **Renovate**: track the `python_version` CI input via Renovate. Each
  `python_version:` in `pull-request.yml`/`merge.yml` carries a
  `# renovate: datasource=github-releases depName=python/cpython` marker, and
  the local regex manager now scans `.github/workflows/*.yml`, so the Python
  version is bumped automatically instead of drifting hardcoded.
- **Dependency**: raise the `arillso.system` lower bound from `>=0.0.17` to
  `>=1.0.0` — the `systemd` role with the `systemd_units` interface the docker
  role now uses is only available from 1.0.0 onwards.
- **Molecule (CI)**: run the docker and k3s scenarios on both Ubuntu 22.04 and
  Debian 12 (was Ubuntu-only), restoring the two-distro coverage from the
  pre-KVM docker-driver setup.
- Align the release workflow with the org convention: set
  `name: Release - Ansible Collection`, simplify `run-name` to
  `Release <ref>`, use a `release-<ref>` concurrency group, rename the job to
  `release`, and pin the reusable workflow to `@2026-06-18`.
- The `python_version` CI input is pinned to `3.13` in `pull-request.yml` and
  `merge.yml`, because `ansible-test sanity` rejects `3.14`. The local
  `.python-version` tracks the newest CPython release (`3.14.7`) and is not
  used by the test matrix.
- Security scan runs as `nightly-security.yml` (`name: Nightly Security Scan`)
  on a daily cron (`0 2 * * *`). Per the repo-standard visibility rule, public
  repos run the scan daily (free Actions minutes); private repos run it weekly.
- `LICENSE` copyright `2025` → `2023-2026` (org range `FIRST-CURRENT`,
  consistent with the README).
- **Repo standard alignment**: dropped scanner configs no consumer reads
  (`.checkov.yml`, `.grype.yaml`, `.jscpd.json`, `.markdown-link-check.json`,
  `.secretlintrc.json`, `.trivy.yaml`) — no reusable workflow or lefthook hook
  passed them to their tools, so they documented settings that never reached a
  scanner. The repo-local community health files (issue templates, PR template,
  `CODEOWNERS`) are gone as well, so the `arillso/.github` org defaults apply
  directly; the copies had drifted, and `CODEOWNERS` replaced the org file
  rather than extending it.
- **helm chart install in the fleet and tailscale molecule prepare steps** now
  uses `helm/helm` v4 (Renovate).
- **Role metadata**: drop EOL Ubuntu `focal` (and Debian `buster` where present)
  from `galaxy_info.platforms` across all roles; ensure `jammy`/`noble` and
  `bullseye`/`bookworm` are listed.
- **Role READMEs**: add a `Troubleshooting` section to the `docker`, `k3s`, and
  `fleet` READMEs and correct the `helm` README, which documented a non-existent
  `helm_version` binary install — the role drives the K3s-embedded Helm
  controller via `HelmChart` CRDs, so the Quick Start now uses `helm_charts`.

## [1.4.0] - 2026-06-12

### Added

- New `k3s_etcd_s3_access_key` / `k3s_etcd_s3_secret_key` variables in the k3s
  role: render `etcd-s3-access-key` / `etcd-s3-secret-key` into the server
  config so scheduled etcd snapshots can authenticate against S3-compatible
  storage (e.g. Cloudflare R2). The config file is deployed with mode `0600`,
  so credentials stay root-only on disk. Both variables are optional and
  omitted when unset — existing consumers are unaffected.
- New `k3s_health_check_delay` / `k3s_health_check_timeout` /
  `k3s_health_check_sleep` variables (defaults `30` / `600` / `10`,
  backwards-compatible) parametrise the server API readiness probe in the
  k3s role. The `wait_for` task previously hard-coded `delay: 30`, an
  unconditional pre-sleep on every run; consumers running against an
  already-converged server can now set `k3s_health_check_delay: 0` to skip
  the idle wait while `timeout`/`sleep` still cover the cold-bootstrap race.

### Changed

- Documented the full etcd snapshot variable family in the k3s role's
  `argument_specs.yml` (`k3s_etcd_expose_metrics`,
  `k3s_etcd_snapshot_schedule_cron`, `k3s_etcd_snapshot_retention`,
  `k3s_etcd_snapshot_dir`, `k3s_etcd_s3`, `k3s_etcd_s3_endpoint`,
  `k3s_etcd_s3_region`, `k3s_etcd_s3_bucket`, `k3s_etcd_s3_folder` plus the two
  new credential variables). These were previously template-only and
  undocumented. All are `required: false` and carry no spec default — the
  template gates each with `is defined`, so a default would change behaviour —
  and the two credential keys are marked `no_log: true`.

### Fixed

- `docker_compose_v2` role: removed bogus `"{{ omit }}"` defaults for optional
  variables. The literal placeholder string broke argument-spec validation for
  non-`str`-typed vars (`docker_compose_v2_scale` as `dict`,
  `_files`/`_profiles`/`_services` as `list[str]`) under Ansible 2.18+.
  Optional vars are now intentionally undefined and the module-call kwargs
  apply `| default(omit)` to emit a real omit sentinel. End behaviour is
  unchanged for consumers that did not override these vars.

## [1.3.13] - 2026-05-03

### Added

- New `k3s_cri_apparmor_profile_enabled` variable (default `true`,
  backwards-compatible) to opt out of deploying the `cri-containerd.apparmor.d`
  profile in the k3s role; when set to `false` the role unloads the profile
  from the kernel, removes the file, and notifies `Restart k3s`. Workaround
  for kernel 6.17 AppArmor profile-stacking bugs
  ([k3s-io/k3s#13625](https://github.com/k3s-io/k3s/issues/13625),
  [containerd/containerd#12886](https://github.com/containerd/containerd/issues/12886))
  which cause pod termination to hang and flood dmesg with SIGURG denials

## [1.3.12] - 2026-04-01

### Changed

- Reverted unrestricted `signal,` AppArmor rule back to targeted peer-specific rules in k3s security profile; restricts signal operations to known peers (host and containerd manager) for a tighter security posture while maintaining full functionality
- Added `signal (send) peer=cri-containerd.apparmor.d` rule to allow container processes to signal each other (e.g. PID 1 sending SIGTERM to children during graceful shutdown)

## [1.3.11] - 2026-03-31

### Fixed

- Replaced restrictive AppArmor signal rules (`signal (receive) peer=unconfined` and `signal (receive) peer=cri-containerd.apparmor.d`) with unrestricted `signal,` in k3s security profile; runc requires full signal capabilities (send/receive) to deliver SIGTERM/SIGKILL to container init processes during pod termination

## [1.3.10] - 2026-03-28

### Fixed

- Deploy `/etc/apparmor.d/cri-containerd.apparmor.d` with `change_profile -> **,` in k3s role;
  on Ubuntu 24.04 (kernel 6.8, AppArmor 4.x) containerd generates this profile dynamically
  without the rule, causing `kubectl exec` to fail with
  `apparmor failed to apply profile: write fsmount:fscontext:proc/thread-self/attr/apparmor/exec:
operation not permitted`. Pre-deploying the fixed profile ensures runc can apply AppArmor
  profiles to exec'd container processes.

## [1.3.9] - 2026-03-28

### Fixed

- Replaced invalid `fsmount,` AppArmor rule (parse error: `unexpected TOK_END_OF_RULE, expecting TOK_MODE`) with `change_profile -> **,` in k3s security profile; this allows containerd to write the target profile name to `/proc/thread-self/attr/apparmor/exec` before exec, which is how AppArmor profiles are applied to container processes

## [1.3.8] - 2026-03-28

### Fixed

- Added `fsmount,` AppArmor rule to k3s security profile; required for AppArmor 4.x (kernel >= 6.x) where containerd writes the AppArmor exec profile via the `fsmount` LSM hook when applying profiles to container processes (`apparmor failed to apply profile: write fsmount:fscontext:proc/thread-self/attr/apparmor/exec: operation not permitted`)
- Moved Docker GPG key from deprecated `/etc/apt/trusted.gpg.d/` to `/etc/apt/keyrings/` and added task to create the keyrings directory; fixes apt warnings on Ubuntu 22.04+ that treat keys outside `/etc/apt/keyrings/` as untrusted

## [1.3.7] - 2026-03-21

### Fixed

- Added AppArmor rule `/proc/thread-self/attr/** rw` to k3s security profile; required for containerd to apply AppArmor profiles to container exec processes (`apparmor failed to apply profile: write /proc/thread-self/attr/apparmor/exec: operation not permitted`)

## [1.3.6] - 2026-03-21

### Fixed

- Fixed k3s binary upgrade being skipped due to HTTP 304 Not Modified from cached ETag; replaced `force: true` workaround with proper SHA256 checksum verification fetched from the k3s GitHub release — Ansible now compares the local binary against the expected checksum locally, bypassing HTTP cache entirely

## [1.3.5] - 2026-03-21

### Fixed

- Fixed invalid AppArmor permission `rwxk` → `rwixk` for `/var/lib/kubelet/plugins/**` in k3s security profile; bare `x` must be preceded by an exec qualifier (`i`, `p`, or `u`)

## [1.3.4] - 2026-03-21

### Fixed

- Added missing AppArmor rule `/var/lib/kubelet/** rwk` to k3s security profile for kubelet pod management including etc-hosts, projected volumes, and plugin sockets
- Added AppArmor rule `/var/lib/kubelet/plugins/** rwxk` for CSI driver and device plugin binary execution
- Added AppArmor rules for CNI state (`/var/lib/cni/** rwk`) and CNI binary execution (`/opt/cni/bin/** rix`)
- Added `unix,` AppArmor rule for Unix domain socket mediation required on kernel ≥ 6.17

## [1.3.3] - 2026-03-20

### Fixed

- Fixed missing `meta/main.yml` in tailscale role causing Galaxy import warning "Could not get role description, no role metadata found" (#57)
- Added missing AppArmor proc rules for containerd: `/proc/thread-self/mountinfo r` and `/proc/*/net/** r` to prevent AppArmor denials in k3s role (#58)

## [1.3.2] - 2026-03-20

### Fixed

- Fixed remaining k3s handler name case mismatches: `reload systemd` → `Reload systemd` and `restart k3s` → `Restart k3s` in systemd service task
- Added `meta: flush_handlers` before k3s server health check to ensure server restarts before agents attempt to connect
- Fixed AppArmor configuration block missing `when: k3s_security_framework == "apparmor"` condition, causing AppArmor tasks to run on all systems
- Renamed `security_framework` set_fact variable to `k3s_security_framework` to follow role naming convention and prevent collisions with other roles

## [1.3.1] - 2026-03-20

### Fixed

- Fixed k3s role handler name case mismatch: `restart k3s` → `Restart k3s` causing deployment failures when k3s binary or config changes trigger a service restart

## [1.3.0] - 2026-03-19

### Added

- Added k3s upgrade path validation: blocks downgrades and enforces one-minor-version-at-a-time upgrades
- Added automatic k3s binary upgrade detection by comparing installed version with target `k3s_version`
- Added upgrade documentation to k3s role README

## [1.2.0] - 2026-03-18

### Added

- Added comprehensive argument specs for K3s role covering networking, storage, security, service, and facts variables (#46)
- Added K3s facts configuration variables (`k3s_facts_collect_cluster_state`, `k3s_facts_collect_service_status`, `k3s_facts_collect_inventory_info`, `k3s_facts_collect_health_metrics`) with expanded fact template (#51)
- Added K3s facts dependency wiring to `arillso.system.facts` role via configurable variables (#51)
- Added `docker_compose_v2_scale` and `docker_compose_v2_build`/`docker_compose_v2_ca_path` argument specs for Docker Compose v2 role (#45)
- Added `fleet_registration_tokens`, Fleet authentication defaults (`fleet_git_username`, `fleet_git_token`, etc.) and missing argument specs (`fleet_dry_run`, `fleet_secret_timeout`, `fleet_resource_timeout`) for Fleet role (#45)
- Added nested `options` for `helm_defaults` in Helm role argument specs (#45)
- Added Makefile with targets for lint, test, format, build, clean, and install-dev (#44)
- Added pyproject.toml with black, isort, ruff, and pytest configuration (#44)
- Added pre-commit configuration with trailing-whitespace, end-of-file-fixer, and ansible-lint hooks (#44)
- Added security scanning configurations: checkov, gitleaks, grype, trivy, secretlint (#44)
- Added markdownlint, markdown-link-check, jscpd, and kics configuration files (#44)

### Changed

- Renamed `k3s_facts_health_check_interval` to `k3s_facts_health_check_timeout` (#51)
- Changed `k3s_enable_helm_integration` default from `true` to `false` (#51)
- Changed `docker_compose_v2_recreate` default from `smart` to `auto` and added type to `docker_compose_v2_pull` (#45)
- Updated `docker_version` default in argument specs to `28.5.2`, `docker_compose_v2_version` to `5.1.0` (#45)
- Renamed Fleet auth variables to use `fleet_` prefix (`git_username` → `fleet_git_username`, etc.) (#45)
- Updated `helm_repositories` default to include `noqa: argument-specs` annotation (#45)
- Replaced `.yamllint.yml` with comprehensive `.yamllint` configuration (stricter rules, 160 char line limit) (#44)
- Modernized `.ansible-lint` configuration (removed `experimental` skip, cleaned up formatting) (#44)
- Expanded `.gitignore` with testing, build, and environment patterns (#44)
- Simplified CONTRIBUTING.md (reduced from 334 to 167 lines, modernized prerequisites to Python 3.12/Ansible 2.18) (#44)
- Migrated pytest configuration from `pytest.ini` to `pyproject.toml` (#44)
- Bumped `requires_ansible` from `>=2.15.5` to `>=2.18.0` in `meta/runtime.yml` (#44)
- Updated Renovate config to pin shared preset version and add custom regex manager for role defaults (#43)
- Updated CI workflows to `@2026-03-09` shared workflow refs (#43)
- Restricted Claude AI workflow triggers to `@claude` mentions only (#43)
- Updated Claude review to trigger only on PR open events (#43)
- Updated Python development dependencies (pytest-cov v7, molecule v26/v25, ansible-lint v26, black v26, sphinx v9, and others) (#47, #48, #49, #50, #52)

### Removed

- Removed `k3s_require_facts_role` variable from K3s defaults (#51)

## [1.1.0] - 2026-03-08

### Changed

- Migrated CI/CD workflows to shared reusable workflows from `arillso/.github`
- Updated Docker Engine default version from 27.5.1 to 28.5.2
- Updated Docker Compose v2 default version from 2.32.4 to 5.1.0
- Updated K3s default version from v1.33.3+k3s1 to v1.35.2+k3s1
- Updated Python development dependencies (pytest-cov, pylint, sphinx-rtd-theme)
- Updated documentation links with UTM tracking parameters
- Excluded `ansible-core` from Renovate updates (version controlled by CI matrix)

### Added

- Added Claude AI workflow for automated issue and PR handling
- Added Claude AI review workflow for pull requests

## [1.0.2] - 2026-01-17

### Fixed

- Fixed K3s role Galaxy validation errors by removing invalid `no_log` field from argument_specs.yml
- Fixed Fleet role Galaxy validation errors by replacing YAML anchor references with explicit descriptions
- Resolved 13 total validation errors preventing proper indexing on Ansible Galaxy
- K3s and Fleet roles now properly documented and searchable on Galaxy

## [1.0.1] - 2026-01-16

### Fixed

- Fixed K3s configuration directory permissions causing unnecessary 'changed' status on every run
- Improved K3s AppArmor profile with comprehensive permissions for container operations
- Added sys_chroot, sys_ptrace, dac_override capabilities
- Added xtables-nft-multi, nft, modprobe subprocess execution permissions
- Expanded proc/sys and sys filesystem access for full K3s functionality
- Added file locking support (k flag) to k3s data directory
- Added ptrace permissions for containerd process management
- Improved Galaxy collection description for better discoverability

### Changed

- Disabled K3s AppArmor profile by default (k3s_apparmor_profile: false)
- K3s configuration directory now created with correct 0700 permissions from the start

## [1.0.0] - 2026-01-15

### Added

- Added new K3s role with comprehensive Kubernetes support (v1.33.3+k3s1)
- Added new Helm role for Kubernetes package management
- Added new Fleet role for Rancher Fleet GitOps management
- Added new Tailscale role with support for all ProxyGroup types (ingress, egress, kube-apiserver)
- Added GitHub issue templates (bug report, documentation, feature request)
- Added GitHub pull request template
- Added comprehensive documentation (AGENTS.md, CONTRIBUTING.md, CLAUDE.md)
- Added filter plugins for Fleet management with 15 unit tests
- Added CI/CD workflow with integrated linting and testing
- Added Molecule tests for Docker and K3s roles
- Added integration tests for Docker and K3s roles
- Added argument_specs.yml for all roles with complete variable documentation
- Added K3s security hardening (SELinux, AppArmor) with auto-detection
- Added K3s auto-facts collection with caching
- Added K3s private registry configuration support
- Added logrotate configuration for K3s logs
- Added EditorConfig for consistent code style
- Added yamllint configuration
- Added pytest configuration
- Added Renovate for automated dependency management
- Added CODEOWNERS file

### Changed

- Updated README to include all 8 roles
- Updated copyright years to 2023-2026 across all files
- Updated ansible-lint configuration to use extended profile
- Updated Docker platform support to EL 8/9
- Updated all roles to use FQCN (Fully Qualified Collection Names)
- Improved role READMEs with links to guide.arillso.io
- Consolidated all tests (unit, molecule, integration) into single CI workflow
- Reduced comments in defaults/main.yml files for better readability
- Refactored Tailscale role to support unified ProxyGroup management

### Removed

- Removed deprecated docker_compose v1 role (migrate to docker_compose_v2)
- Removed dependabot configuration (replaced by Renovate)
- Removed pre-commit configuration
- Removed separate linter workflow (integrated into ci.yml)
- Removed RHEL 7 support from Docker role

### Fixed

- Fixed all YAML linting issues (document-start, comments-indentation, line-length)
- Fixed all ansible-lint violations (FQCN, schema, task-key-order)
- Fixed ansible-test sanity errors (shebangs, empty-init)
- Fixed platform schema validation for Ansible Galaxy
- Fixed Jinja2 template shebangs to avoid sanity errors
- Fixed license header consistency (MIT throughout)

## [0.0.7] - 2024-02-16

### Added

- Added meta documentation

## [0.0.6] - 2024-02-16

### Fixed

- Fixed docker-compose v2 scale functionality

### Changed

- Updated super-linter from version 5 to 6

## [0.0.5] - 2024-02-12

### Added

- Added docker_compose_v2 role for Docker Compose v2 support

## [0.0.4] - 2023-11-29

### Added

- Initial collection structure with docker role
- Added docker_compose role
- Added docker_login role
- Added k3s role
- Added fleet role
- Added helm role
- Added tailscale role

## [0.0.3] - 2023-11-29

### Changed

- Collection metadata improvements

## [0.0.2] - 2023-11-18

### Changed

- Role refinements and bug fixes

## [0.0.1] - 2023-11-12

### Added

- Initial release of arillso.container collection
- Basic collection structure
- Initial CI/CD workflows
