/**
 * ItemList markup for the Annex XIII data-point checklist.
 *
 * The 71 rows only existed as an HTML table, so an extractor that flattens
 * cells loses the row boundaries and with them the legal-basis column. Emitting
 * the same rows as ItemList gives answer engines a stable, typed view of what
 * the page actually contains.
 */

export type ChecklistItem = {
  no: string;
  name: string;
  legal: string;
  desc: string;
  owner: string;
  tier: string;
  date: string;
};

export function buildChecklistSchema(
  items: ChecklistItem[],
  pageUrl: string,
  title: string,
  description: string
) {
  const base = pageUrl.replace(/\/$/, '');

  return {
    '@type': 'ItemList',
    '@id': `${base}/#checklist`,
    name: title,
    description,
    numberOfItems: items.length,
    itemListOrder: 'https://schema.org/ItemListOrderAscending',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: `${item.no} ${item.name}`,
      // Legal basis, data owner, access tier and mandate date are the four facts
      // a compliance reader needs alongside the attribute name.
      description: `${item.desc} | Legal basis: ${item.legal} | Data owner: ${item.owner} | Access tier: ${item.tier} | Mandatory from: ${item.date}`,
    })),
  };
}
