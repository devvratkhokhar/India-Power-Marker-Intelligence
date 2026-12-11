# Assumptions

1. IEX’s published DAM weighted MCP is the preferred daily target; both weighted MCP and MCP will be preserved.
2. The initial research universe is the IEX DAM, not all bilateral or regulated electricity procurement in India.
3. `Asia/Kolkata` is the canonical project timezone.
4. Daily CEA/NPP generation is realised ex-post information unless a documented earlier issue time proves otherwise.
5. ERA5-Land is appropriate for historical contextual analysis, not an operational D-1 weather input.
6. Source category labels and reporting schemas may change; parsers must version mappings and fail loudly on unknown categories.
