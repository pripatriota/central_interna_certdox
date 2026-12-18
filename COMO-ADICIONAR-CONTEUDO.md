# Central Interna CertDox: como adicionar conteúdo

## Estrutura de pastas

```
index.html                     Central Interna (só para o time)
cliente.html                   página para clientes (só o que o cliente pode ver)
conteudo-cliente.js            lista de conteúdos para clientes (alimenta as duas páginas)
assets/img/                    logos da CertDox
arquivos/<sistema>/            documentos, planilhas, PDFs e outros arquivos para baixar
guias/<sistema>/               páginas dos guias rápidos (imagens .webp)
videos/<sistema>/              vídeos (.mp4) e capas (.jpg)
```

Sistemas (uma subpasta em guias/ e em videos/ para cada):
certdox, portal-de-certidoes, portal-de-registros, portal-de-itbi,
portal-de-certificados, portal-de-formalizacao-digital, signdox.

Regra de nomes: minúsculas, sem acentos e sem espaços (use hífen).

## Subir no provedor

Envie a pasta inteira mantendo a estrutura (index.html na raiz, subpastas ao lado).
Os caminhos do index.html são relativos, então funciona em qualquer endereço ou subpasta.

## Adicionar um guia

1. Salve as páginas em `guias/<sistema>/<nome>-1.webp`, `-2.webp`, ...
2. Em `index.html`, dentro de `const GUIAS=[`, acrescente:

```js
{sis:"Portal de Registros",pub:"time",t:"Título do guia",d:"Resumo em uma frase.",min:4,pages:3,img:"guias/portal-de-registros/nome-do-guia",data:"15/12/2026"},
```

`pages` é o número de imagens e `img` é o caminho sem o `-1.webp`.
Para um guia em PDF ou link, troque `pages` e `img` por `url:"guias/portal-de-registros/arquivo.pdf"`.

## Adicionar um vídeo

1. Salve `videos/<sistema>/<nome>.mp4` e `videos/<sistema>/<nome>.jpg`.
2. Em `index.html`, dentro de `const VIDEOS=[`, acrescente:

```js
{sis:"Portal de Registros",pub:"todos",t:"Título do vídeo",d:"Resumo em uma frase.",dur:"1:30",src:"videos/portal-de-registros/nome.mp4",poster:"videos/portal-de-registros/nome.jpg"},
```

## Adicionar uma novidade

Novidades são só texto. Em `const NOVIDADES=[`, acrescente:

```js
{sis:"CertDox",ver:"Melhoria",data:"Dez/2026",pub:"time",t:"Título",d:"Resumo.",url:"#guias"},
```

## Campos

- `sis`: nome do sistema exatamente como aparece nos filtros.
- `pub`: `todos` (todo o time), `time` (Operações) ou `cliente` (telas do cliente).
- Sistema novo: inclua uma cor em `const COR={...}`; sem ela, usa a cor da CertDox.


## Adicionar um documento ou arquivo

1. Salve o arquivo em `arquivos/<sistema>/nome-do-arquivo.pdf` (minúsculas, sem espaços e sem acentos).
2. Se for **só interno**, em `index.html`, dentro de `const ARQUIVOS=[`, acrescente:

```js
{sis:"Portal de Certidões",t:"Título",d:"Resumo em uma frase.",ext:"PDF",tam:"1,2 MB",url:"arquivos/portal-de-certidoes/nome-do-arquivo.pdf",data:"16/12/2026"},
```

3. Se **pode ser enviado ao cliente**, acrescente o mesmo item em `conteudo-cliente.js`, dentro de `arquivos:[`.

## Selos de sinalização

Todo guia, vídeo e arquivo da Central Interna mostra um selo:
- verde "✓ Pode enviar ao cliente": item que está em `conteudo-cliente.js`;
- cinza "Só uso interno": todos os demais.

## Conteúdo para clientes (B2C)

A página `cliente.html` mostra só o que estiver em `conteudo-cliente.js`. Na Central Interna,
esses mesmos itens aparecem com o selo "Pode enviar ao cliente" e na seção "Para clientes", que tem o botão para copiar o link.

1. Salve o vídeo ou as imagens nas pastas `videos/` ou `guias/`, como de costume.
2. Em `conteudo-cliente.js`, acrescente o item em `videos:[` ou `guias:[` (mesmo formato dos itens acima).
3. Para tirar um conteúdo do cliente, apague o item desse arquivo. Se ele ainda for útil ao time, acrescente-o em `index.html`.

Antes de publicar para clientes, confira se o material não mostra dados de outros clientes, valores, regras de negócio ou telas internas.

Atenção: no GitHub Pages, o repositório público deixa todos os arquivos acessíveis a quem souber o endereço, inclusive os internos.
A separação entre as páginas organiza o que é divulgado, mas não protege o conteúdo interno.

## Novidades

As novidades ficam em `novidades.js` e os links dos formulários de homologação em `formularios.js`.
Elas são atualizadas automaticamente, todo dia às 17h, a partir do canal gmud: veja `docs/NOVIDADES-AUTOMATICAS.md`.
Para adicionar uma à mão, inclua um item no início da lista em `novidades.js` (campos: sis, ver, data, pub, t, d, url ou cards).
