# dev-fixtures

This folder ships empty on purpose. The dev toggle (shown only when `import.meta.env.DEV` is true) reads `*.json` files
from here to preview highlighting.

Every fixture must come from a real engine run on corpus records. Do not write one by hand and do not commit one: the
`no-sample-verse` test fails if a `.json` file is committed here.
