// Разово 01.12.2026: пригласительная ссылка в канал экономики для Facebook (видно, сколько пришло из FB). Удалить после.
export async function onRequestGet({ env, request }) {
  const u = new URL(request.url);
  if (u.searchParams.get('k') !== 'link0112') return new Response('нет', { status: 403 });
  const r = await (await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/createChatInviteLink`, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: '@ispaniya_ekonomika', name: 'Facebook — 5-я новость «деньги»' }),
  })).json();
  return Response.json({ ok: r.ok, link: r.result && r.result.invite_link, err: r.description || null });
}
