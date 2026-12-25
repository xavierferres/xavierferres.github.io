const picker = document.querySelector('#topic');
const posts = [...document.querySelectorAll('[data-topic]')];
const count = document.querySelector('#count');
function showTopic() {
  const topic = new URLSearchParams(location.search).get('topic');
  picker.value = posts.some(post => post.dataset.topic === topic) ? topic : '';
  let visible = 0;
  for (const post of posts) {
    post.hidden = Boolean(picker.value && picker.value !== post.dataset.topic);
    if (!post.hidden) visible++;
  }
  count.textContent = visible + (visible === 1 ? ' post' : ' posts');
}
picker.addEventListener('change', () => {
  const url = new URL(location.href);
  if (picker.value) url.searchParams.set('topic', picker.value);
  else url.searchParams.delete('topic');
  if (location.protocol === 'file:') {
    location.replace(url.href);
    return;
  }
  history.replaceState(null, '', url.href);
  showTopic();
});
window.addEventListener('pageshow', showTopic);
showTopic();
picker.parentElement.hidden = false;
