import * as vscode from 'vscode';
import { execSync } from 'child_process';

export function activate(context: vscode.ExtensionContext) {
    const config = vscode.workspace.getConfiguration('ailex');

    function runAilex(request: string, domain?: string): string {
        const apiKey    = config.get<string>('apiKey')     || process.env.ANTHROPIC_API_KEY || '';
        const projectDir= config.get<string>('projectDir') || vscode.workspace.rootPath   || '.';
        const budget    = config.get<number>('sessionBudget') || 5.0;
        const fmt       = config.get<string>('format') || 'concise';
        const domainArg = domain ? `--domain ${domain}` : '';

        const escapedReq = request.replace(/"/g, '\\"').replace(/\n/g, ' ');
        const cmd = [
            `ANTHROPIC_API_KEY="${apiKey}"`,
            `python -m ailex_pilot.cli ask "${escapedReq}"`,
            `--dir "${projectDir}" --budget ${budget} --format ${fmt} --no-exec`,
            domainArg,
        ].filter(Boolean).join(' ');

        try {
            return execSync(cmd, { encoding: 'utf8', timeout: 120000, cwd: projectDir });
        } catch (e: any) {
            return e.stdout || e.message || 'AILEX error';
        }
    }

    function getSelection(): string {
        const editor = vscode.window.activeTextEditor;
        if (!editor) return '';
        const sel = editor.selection;
        return sel.isEmpty
            ? editor.document.getText()
            : editor.document.getText(sel);
    }

    function getFileContext(): string {
        const editor = vscode.window.activeTextEditor;
        if (!editor) return '';
        const doc  = editor.document;
        const lang = doc.languageId;
        return `File: ${doc.fileName} (${lang})\n`;
    }

    async function showResult(title: string, content: string) {
        const panel = vscode.window.createWebviewPanel(
            'ailexResult', `AILEX: ${title}`,
            vscode.ViewColumn.Beside,
            { enableScripts: false }
        );
        panel.webview.html = `<!DOCTYPE html>
<html><head><style>
body { font-family: var(--vscode-editor-font-family); padding: 16px;
       color: var(--vscode-editor-foreground); background: var(--vscode-editor-background); }
pre  { white-space: pre-wrap; line-height: 1.5; }
h2   { color: var(--vscode-textLink-foreground); }
</style></head>
<body><h2>AILEX Pilot — ${title}</h2><pre>${content.replace(/</g,'&lt;').replace(/>/g,'&gt;')}</pre>
</body></html>`;
    }

    context.subscriptions.push(
        vscode.commands.registerCommand('ailex.ask', async () => {
            const code = getSelection();
            const q    = await vscode.window.showInputBox({ prompt: 'Ask AILEX about this code' });
            if (!q) return;
            vscode.window.withProgress({ location: vscode.ProgressLocation.Notification, title: 'AILEX thinking…' }, async () => {
                const result = runAilex(`${getFileContext()}${q}\n\nCode:\n${code.slice(0,3000)}`);
                await showResult('Response', result);
            });
        }),

        vscode.commands.registerCommand('ailex.fix', async () => {
            const code = getSelection();
            if (!code) { vscode.window.showWarningMessage('Select code to fix'); return; }
            vscode.window.withProgress({ location: vscode.ProgressLocation.Notification, title: 'AILEX fixing…' }, async () => {
                const result = runAilex(`${getFileContext()}Fix this code:\n${code.slice(0,3000)}`, 'bug');
                await showResult('Fix', result);
            });
        }),

        vscode.commands.registerCommand('ailex.explain', async () => {
            const code = getSelection();
            if (!code) { vscode.window.showWarningMessage('Select code to explain'); return; }
            vscode.window.withProgress({ location: vscode.ProgressLocation.Notification, title: 'AILEX explaining…' }, async () => {
                const result = runAilex(`${getFileContext()}Explain this code in detail:\n${code.slice(0,3000)}`);
                await showResult('Explanation', result);
            });
        }),

        vscode.commands.registerCommand('ailex.tests', async () => {
            const code = getSelection();
            if (!code) { vscode.window.showWarningMessage('Select code to generate tests for'); return; }
            vscode.window.withProgress({ location: vscode.ProgressLocation.Notification, title: 'AILEX generating tests…' }, async () => {
                const result = runAilex(`${getFileContext()}Generate comprehensive unit tests for:\n${code.slice(0,3000)}`, 'testing');
                await showResult('Tests', result);
            });
        }),

        vscode.commands.registerCommand('ailex.cost', () => {
            const projectDir = config.get<string>('projectDir') || vscode.workspace.rootPath || '.';
            try {
                const result = execSync('python -m ailex_pilot.cli cost', { encoding: 'utf8', cwd: projectDir });
                vscode.window.showInformationMessage(result.slice(0, 200));
            } catch (e: any) {
                vscode.window.showErrorMessage('AILEX cost: ' + e.message);
            }
        })
    );

    vscode.window.setStatusBarMessage('$(robot) AILEX Pilot ready', 3000);
}

export function deactivate() {}
