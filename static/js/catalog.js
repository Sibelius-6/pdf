(() => {
  const input = document.getElementById('filter');
  const status = document.getElementById('results');
  const summary = status.textContent;
  const normalize = value => value.toLowerCase().replace(/[\s_.-]+/g, '');
  const groups = Array.from(document.querySelectorAll('.term-group'), group => ({
    group,
    rows: Array.from(group.querySelectorAll('li'), row => ({
      row,
      filename: normalize(row.querySelector('.pdf-name').textContent),
      term: normalize(group.dataset.term)
    }))
  }));

  function filter() {
    const query = normalize(input.value);
    let total = 0;
    for (const { group, rows } of groups) {
      let matches = 0;
      for (const { row, filename, term } of rows) {
        row.hidden = !filename.includes(query) && !term.includes(query);
        if (!row.hidden) matches++;
      }
      group.hidden = matches === 0;
      total += matches;
    }
    if (!query) status.textContent = summary;
    else if (total) status.textContent = total === 1 ? '1 matching PDF' : total + ' matching PDFs';
    else status.textContent = 'No matching PDFs. Try a course number or a term.';
  }

  document.getElementById('catalog-filter').hidden = false;
  input.addEventListener('input', filter);
  window.addEventListener('pageshow', filter);
})();
