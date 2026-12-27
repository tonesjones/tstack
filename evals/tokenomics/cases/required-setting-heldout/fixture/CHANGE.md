# Change: no more default region

`region` must now be set. `load` raises ValueError with `region is not set` when it is missing, empty, or only spaces. Region names ignore case and surrounding spaces, and are stored in lower case. An unknown region raises ValueError with the name as the user wrote it.
