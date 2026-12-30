-- Tout le monde commence avec 500 000 essences au lieu de 600. Les comptes deja ouverts recoivent la difference, comme s'ils avaient commence ainsi.
alter table profils alter column essence set default 500000;
update profils set essence = essence + 499400;
