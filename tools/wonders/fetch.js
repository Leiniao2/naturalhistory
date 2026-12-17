// Runs in the Google Flow project page (javascript_tool). IDS = [[id, prompt prefix]] from
// `prompts.py ids 99`. The library lists each image beside its prompt (the image's alt text no
// longer carries it), so each image is matched by the prompt text of its row; it is downloaded at
// full size (=s0) as nhw_<id>.<ext> into ~/Downloads (then collect.sh). The list only renders the
// rows on screen: scroll and run it again until nothing is missing. Returns what it found.
async function nhwFetch(IDS, got = new Set()) {
  const norm = s => s.replace(/\s+/g, ' ').trim().toLowerCase();
  const rowText = img => {
    let a = img;
    for (let d = 0; a && d < 15; d++, a = a.parentElement)
      if ((a.innerText || '').includes('Epic heroic')) return norm(a.innerText.replace(/^(download|undo|delete)\n/gm, ''));
    return '';
  };
  const imgs = [...document.querySelectorAll('img')].filter(i => i.naturalWidth > 200 && i.src.includes('/asb/'));
  const done = [];
  for (const [id, prefix] of IDS) {
    if (got.has(id)) continue;
    const im = imgs.find(i => rowText(i).startsWith(norm(prefix)));
    if (!im) continue;
    const url = im.src.replace(/=s\d+(-rw)?$/, '') + '=s0';
    const blob = await (await fetch(url)).blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `nhw_${id}.${blob.type.includes('png') ? 'png' : blob.type.includes('webp') ? 'webp' : 'jpg'}`;
    document.body.appendChild(a); a.click(); a.remove();
    await new Promise(r => setTimeout(r, 300));
    got.add(id); done.push(id);
  }
  return { done, missing: IDS.map(x => x[0]).filter(i => !got.has(i)) };
}
