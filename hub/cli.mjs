#!/usr/bin/env node
/**
 * AILEX Hub CLI — Generate images and chat via ChatGPT
 *
 * Usage:
 *   node cli.mjs image "prompt" [--out file.png]
 *   node cli.mjs chat "message"
 *   node cli.mjs status
 */

import { writeFileSync, existsSync, readFileSync, unlinkSync } from 'fs';
import { execSync } from 'child_process';
import { createInterface } from 'readline';
import { join } from 'path';

const HUB = process.env.HUB_URL || 'http://localhost:4290';
const args = process.argv.slice(2);
const cmd = args[0];

const rl = createInterface({ input: process.stdin, output: process.stdout });
const ask = (q) => new Promise(res => rl.question(q, res));

async function main() {
  if (!cmd || cmd === 'help') {
    console.log(`
AILEX Hub CLI

Commands:
  image <prompt>  [--out file]   Generate image via ChatGPT (with approval)
  chat <message>                 Send chat via ChatGPT
  status                         Hub + bridge status
  inject                         Print bridge inject script
  preview <file>                 Preview image in terminal

Examples:
  node cli.mjs image "a golden heraldic lion" --out lion.png
  node cli.mjs chat "explain quantum physics"
  node cli.mjs status
`);
    rl.close();
    return;
  }

  if (cmd === 'status') { await statusCmd(); rl.close(); return; }
  if (cmd === 'inject') { await injectCmd(); rl.close(); return; }
  if (cmd === 'preview') {
    const f = args[1];
    if (!f) { console.error('Usage: cli.mjs preview <file>'); rl.close(); return; }
    await previewFile(f);
    rl.close();
    return;
  }

  if (cmd === 'image') {
    const prompt = args[1];
    if (!prompt) { console.error('Missing prompt. Usage: cli.mjs image "prompt" [--out file]'); rl.close(); process.exit(1); }
    const outIdx = args.indexOf('--out');
    const out = outIdx >= 0 ? args[outIdx + 1] : null;
    await imageCmd(prompt, out);
    rl.close();
    return;
  }

  if (cmd === 'chat') {
    const msg = args[1];
    if (!msg) { console.error('Missing message. Usage: cli.mjs chat "message"'); rl.close(); process.exit(1); }
    await chatCmd(msg);
    rl.close();
    return;
  }

  console.error('Unknown command:', cmd);
  rl.close();
  process.exit(1);
}

async function statusCmd() {
  try {
    const r = await fetch(`${HUB}/status`);
    const d = await r.json();
    console.log(`Hub:      ✅ running`);
    console.log(`Bridge:   ${d.bridge === 'connected' ? '✅ connected' : '❌ disconnected'}`);
    console.log(`Pending:  ${d.pending}`);
    console.log(`Uptime:   ${Math.floor(d.uptime)}s`);
  } catch {
    console.log('Hub:      ❌ offline');
    console.log('Start with: node ~/.ailex-hub/server.mjs');
  }
}

async function injectCmd() {
  try {
    const r = await fetch(`${HUB}/bridge-script`);
    const code = await r.text();
    console.log(code);
  } catch {
    console.error('Hub not running. Start with: node ~/.ailex-hub/server.mjs');
  }
}

async function previewFile(filePath) {
  const abs = filePath.startsWith('/') ? filePath : join(process.cwd(), filePath);
  if (!existsSync(abs)) { console.error('File not found:', abs); return; }
  console.log(`Opening preview: ${abs}`);
  try {
    execSync(`am start -a android.intent.action.VIEW -d "file://${abs}" -t "image/*" 2>/dev/null`, { stdio: 'inherit' });
  } catch {
    // Fallback: try termux-open
    try { execSync(`termux-open "${abs}"`, { stdio: 'inherit' }); }
    catch { console.log('Cannot preview. File saved at:', abs); }
  }
}

async function imageCmd(prompt, outFile) {
  console.log(`\n🎨 Generating: "${prompt.substring(0, 100)}..."`);

  try {
    const r = await fetch(`${HUB}/v1/images/generations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        prompt,
        n: 1,
        size: '1024x1024',
        response_format: 'url',
      }),
    });

    const data = await r.json();

    if (!r.ok) {
      console.error('❌', data.error || JSON.stringify(data));
      process.exit(1);
    }

    const images = data.data || [];
    if (images.length === 0 || (!images[0]?.url && !images[0]?.b64_json)) {
      console.error('❌ No images returned');
      process.exit(1);
    }

    const img = images[0];
    const tmpFile = join(process.env.HOME || '/tmp', `.ailex-preview-${Date.now()}.png`);

    // Save to temp for preview
    if (img.b64_json) {
      const buf = Buffer.from(img.b64_json, 'base64');
      writeFileSync(tmpFile, buf);
    } else if (img.url?.startsWith('http')) {
      try {
        execSync(`curl -sL -o "${tmpFile}" "${img.url}"`, { stdio: 'pipe' });
      } catch {
        console.log('Image URL:', img.url);
        console.log('Could not download automatically.');
        return;
      }
    } else if (img.url) {
      // Might be a data URI or path
      console.log('Image data:', img.url.substring(0, 100));
      return;
    }

    // Check file was saved
    if (!existsSync(tmpFile)) {
      console.error('❌ Failed to save preview file');
      return;
    }

    const size = readFileSync(tmpFile).length;
    console.log(`\n✅ Image generated (${(size / 1024).toFixed(1)}KB)`);

    // Open preview in Android image viewer
    console.log('\n📱 Opening preview...');
    try {
      execSync(`am start -a android.intent.action.VIEW -d "file://${tmpFile}" -t "image/*" 2>/dev/null`, { stdio: 'inherit' });
    } catch {
      try { execSync(`termux-open "${tmpFile}"`, { stdio: 'inherit' }); } catch {}
    }

    // Ask for approval
    console.log('\n────────────────────────────');
    const answer = await ask('Approve this image? [y/n/r(etry)/q]: ');
    const choice = answer.trim().toLowerCase();

    if (choice === 'y' || choice === 'yes') {
      const finalPath = outFile || join(process.cwd(), `image-${Date.now()}.png`);
      // Copy from tmp to final
      const buf = readFileSync(tmpFile);
      writeFileSync(finalPath, buf);
      console.log(`\n✅ Saved: ${finalPath} (${(buf.length / 1024).toFixed(1)}KB)`);
      // Clean temp
      try { unlinkSync(tmpFile); } catch {}
    } else if (choice === 'r' || choice === 'retry') {
      console.log('\n🔄 Retrying with same prompt...');
      try { unlinkSync(tmpFile); } catch {}
      await imageCmd(prompt, outFile);
    } else {
      console.log('\n❌ Rejected. Image discarded.');
      try { unlinkSync(tmpFile); } catch {}
    }

  } catch (err) {
    console.error('Error:', err.message);
    process.exit(1);
  }
}

async function chatCmd(msg) {
  console.log(`💬 "${msg.substring(0, 80)}..."`);

  try {
    const r = await fetch(`${HUB}/v1/chat/completions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        messages: [{ role: 'user', content: msg }],
        model: 'auto',
      }),
    });

    const data = await r.json();

    if (!r.ok) {
      console.error('❌', data.error || JSON.stringify(data));
      process.exit(1);
    }

    const text = data.choices?.[0]?.message?.content || '(no response)';
    console.log('\n' + text);
  } catch (err) {
    console.error('Error:', err.message);
    process.exit(1);
  }
}

main();
