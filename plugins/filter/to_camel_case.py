# -*- coding: utf-8 -*-

# Copyright: (c) 2024-2026, Arillso
# MIT License (see LICENSE or https://opensource.org/licenses/MIT)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

# The filter lives in its own file because ansible-doc and antsibull-docs read
# only one DOCUMENTATION block per file; next to fleet_transform_targets it
# showed that filter's docs.

DOCUMENTATION = r'''
---
name: to_camel_case
version_added: "1.0.0"
short_description: Convert snake_case string to camelCase
description:
    - Converts a snake_case string to camelCase format.
    - Useful for transforming Ansible variable names to API-compatible formats.
    - Preserves the first word in lowercase and capitalizes the first letter of subsequent words.
options:
    _input:
        description:
            - String in snake_case format to be converted.
        type: string
        required: true
author:
    - Arillso
'''

EXAMPLES = r'''
# Convert a single string
- name: Transform variable name
  debug:
      msg: "{{ 'cluster_selector' | arillso.container.to_camel_case }}"
  # Returns: clusterSelector

# Use in variable transformation
- name: Create API payload
  set_fact:
      api_field: "{{ field_name | arillso.container.to_camel_case }}"
  vars:
      field_name: "match_labels"
  # Results in: matchLabels
'''

RETURN = r'''
_value:
    description: String converted to camelCase format.
    type: string
    returned: always
'''

from ansible_collections.arillso.container.plugins.filter.fleet_filters import to_camel_case


class FilterModule:
    """Ansible filter module for snake_case to camelCase conversion."""

    def filters(self):
        return {'to_camel_case': to_camel_case}
