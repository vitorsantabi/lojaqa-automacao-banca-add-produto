import { test as base, expect } from './auth.fixture';
import type { APIResponse } from '@playwright/test';

// Exibe as chamadas reais do APIRequestContext sem duplicá-las nem mostrar credenciais.
export const test = base.extend({
  request: async ({ request, page, baseURL }, use, info) => {
    await page.setContent(`<!doctype html><html lang="pt-BR"><meta charset="utf-8">
      <style>
        body { margin: 54px 7%; background: #f4f7fa; color: #102b43; font: 21px system-ui }
        header, li { display: flex; justify-content: space-between; align-items: center }
        header { color: #22627a; font-weight: 650 }
        h1 { margin: 16px 0 32px; font-size: 32px }
        ol { padding: 0; background: white; border-top: 4px solid #22627a }
        li { padding: 13px 20px; border-bottom: 1px solid #d4e1e5; font: 20px monospace }
        b { color: #135d83; width: 105px }
        span { flex: 1 }
        li strong { color: #135d83 }
        li strong[data-alert="true"] { color: #994a0b }
        #estado[data-status="passed"] { color: #00734b }
        #estado[data-status="failed"], #estado[data-status="timedOut"] { color: #ae3025 }
      </style>
      <header>LojaQA · Módulo 10 / Registro de API<strong id="estado">HTTP</strong></header>
      <h1></h1><ol></ol></html>`);
    await page.locator('h1').evaluate((el, title) => el.textContent = title, info.title);

    const monitored = new Proxy(request, {
      get(target, key) {
        const method = Reflect.get(target, key);
        if (!['get', 'post', 'put', 'delete', 'patch', 'head'].includes(String(key))) {
          return typeof method === 'function' ? method.bind(target) : method;
        }
        return async (url: string, options?: unknown): Promise<APIResponse> => {
          const { host, pathname } = new URL(url, baseURL);
          const row = await page.evaluateHandle(([verb, server, route]) => {
            document.querySelector('#estado')!.textContent = server;
            const li = document.createElement('li');
            li.innerHTML = '<b></b><span></span><strong>Aguardando</strong>';
            li.querySelector('b')!.textContent = verb;
            li.querySelector('span')!.textContent = route;
            document.querySelector('ol')!.append(li);
            return li.querySelector('strong')!;
          }, [String(key).toUpperCase(), host, pathname]);
          let status = 'Sem resposta';
          try {
            const response: APIResponse = await method.call(target, url, options);
            status = 'HTTP ' + response.status();
            return response;
          } finally {
            await row.evaluate((el, value) => {
              el.textContent = value;
              el.dataset.alert = String(!/^HTTP [23]/.test(value));
            }, status);
          }
        };
      }
    });
    await use(monitored);

    const status = info.status ?? 'interrupted';
    await page.locator('#estado').evaluate((el, result) => {
      el.dataset.status = result;
      el.textContent = result === 'passed' ? 'Aprovado' : result === 'failed' ? 'Falhou' : result;
    }, status);
    // Manter o resultado legível no fim do vídeo, inclusive em chamadas muito rápidas.
    await page.waitForTimeout(800);
  }
});

export { expect };
