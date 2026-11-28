// People panel: enroll from the camera, from photos or from a library folder (Figma "Web · 2 Enroll").
import { MATCH } from '../contracts.js';
import { escapeHtml, icon, initial, snapshot } from './shell.js';

function slots(shots) {
  const out = [];
  for (let i = 0; i < MATCH.maxPhotosPerPerson; i += 1) {
    if (i < shots) out.push(snapshot(i, 'size-60 shot'));
    else out.push(`<span class="slot${i === shots ? ' is-next' : ''}"></span>`);
  }
  return out.join('');
}

export function renderPeople({ people, draft, message, folderSupported = false }) {
  const max = MATCH.maxPhotosPerPerson;
  const full = draft.shots >= max;
  const capture = full
    ? `<button type="button" class="btn btn-primary btn-grow" data-action="capture" disabled>All ${max} shots taken${icon('webcam')}</button>`
    : `<button type="button" class="btn btn-primary btn-grow" data-action="capture">Capture shot ${draft.shots + 1}${icon('webcam')}</button>`;
  const done = draft.shots > 0 ? '<button type="button" class="btn btn-secondary" data-action="new-person">Done</button>' : '';
  const folder = folderSupported
    ? `<button type="button" class="drop" data-action="pick-folder">${icon('folder', 'icon-20')}<span class="drop-text"><span class="t-label-m">Choose a library folder</span><span class="t-mono-s c-tertiary">library/&lt;Person Name&gt;/*.jpg<br>Chrome and Edge only</span></span></button>`
    : `<p class="drop is-disabled">${icon('folder', 'icon-20')}<span class="drop-text"><span class="t-label-m">Choose a library folder</span><span class="t-mono-s c-tertiary">library/&lt;Person Name&gt;/*.jpg<br>Needs Chrome or Edge</span></span></p>`;
  const library = people.length === 0
    ? '<p class="t-body-s c-tertiary">Nobody enrolled yet.</p>'
    : `<ul class="people">${people.map((p) => `<li class="event-row"><span class="avatar">${initial(p.name)}</span><span class="event-body"><span class="event-name">${escapeHtml(p.name)}</span><span class="event-meta">${p.embeddings.length} of ${max} shots</span></span><button type="button" class="btn btn-s btn-ghost" data-action="remove-person" data-id="${escapeHtml(p.id)}">Remove</button></li>`).join('')}</ul>`;
  return '<h2 class="t-h3">Enroll a person</h2>'
    + `<label class="field"><span class="field-label">Name</span><input class="input input-sans" id="enroll-name" name="name" value="${escapeHtml(draft.name)}" autocomplete="off" maxlength="60" placeholder="Their first name"></label>`
    + `<div class="shots-block"><span class="field-label">Shots</span><div class="shots" aria-label="${draft.shots} of ${max} shots">${slots(draft.shots)}</div><p class="t-body-s c-tertiary">Change the angle a little between shots. Five is enough.</p></div>`
    + `<div class="actions">${capture}${done}</div>`
    + (message ? `<p class="message" role="status">${escapeHtml(message)}</p>` : '')
    + '<hr class="divider">'
    + '<p class="field-label">Or add photos</p>'
    + `<button type="button" class="drop" data-action="add-photos" id="drop-zone">${icon('upload', 'icon-20')}<span class="drop-text"><span class="t-label-m">Drop photos here</span><span class="t-mono-s c-tertiary">JPG or PNG, one face per photo</span></span></button>`
    + folder
    + `<p class="lock-note">${icon('lock', 'icon-16')}<span>Photos never leave this browser. Remove a person to delete their shots.</span></p>`
    + '<p class="t-caps c-tertiary">In this browser</p>'
    + library;
}
