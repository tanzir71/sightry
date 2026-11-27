// People panel: enrol with the camera and manage the in-browser library.
import { MATCH } from '../contracts.js';
import { escapeHtml } from './shell.js';

export function renderPeople({ people, draft, message }) {
  const max = MATCH.maxPhotosPerPerson;
  const shots = Array.from({ length: max }, (_, i) => `<span class="shot${i < draft.shots ? ' is-filled' : ''}"></span>`).join('');
  const full = draft.shots >= max;
  const capture = full
    ? '<button type="button" class="btn btn-primary" data-action="capture" disabled>All 5 shots taken</button>'
    : `<button type="button" class="btn btn-primary" data-action="capture">Capture shot ${draft.shots + 1}</button>`;
  const another = draft.shots > 0 ? '<button type="button" class="btn btn-ghost" data-action="new-person">Enroll someone else</button>' : '';
  const list = people.length === 0
    ? '<p class="empty">Nobody enrolled yet.</p>'
    : `<ul class="people">${people.map((p) => `<li class="person"><span class="avatar" aria-hidden="true">${escapeHtml(p.name.slice(0, 1).toUpperCase())}</span><span class="person-name">${escapeHtml(p.name)}</span><span class="person-meta">${p.embeddings.length} of ${max} shots</span><button type="button" class="btn btn-ghost" data-action="remove-person" data-id="${escapeHtml(p.id)}">Remove</button></li>`).join('')}</ul>`;
  return '<h2>Enroll a person</h2>'
    + `<label class="field"><span>Name</span><input id="enroll-name" name="name" value="${escapeHtml(draft.name)}" autocomplete="off" maxlength="60"></label>`
    + `<div class="shots" aria-label="${draft.shots} of ${max} shots">${shots}</div>`
    + '<p class="hint">Face the camera, then turn slightly between shots. Five is enough.</p>'
    + `<div class="actions">${capture}${another}</div>`
    + (message ? `<p class="message" role="status">${escapeHtml(message)}</p>` : '')
    + '<h3>Library</h3>'
    + list
    + '<p class="fine">Photos never leave this browser. Remove a person to delete their shots.</p>';
}
