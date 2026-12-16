export async function POST(request: Request) {
  const data = Object.fromEntries(await request.formData());
  console.log('feedback', data);
  return Response.json({ ok: true });
}
