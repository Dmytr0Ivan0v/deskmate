// A school's colour from data-accent to --school: the CSP allows no style attribute in the markup.
export function paint(root: ParentNode): void {
  for (const node of root.querySelectorAll<HTMLElement>('[data-accent]')) {
    node.style.setProperty('--school', node.dataset['accent'] ?? '');
  }
}
