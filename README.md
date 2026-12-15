# Central Interna CertDox: como adicionar conteúdo

## Estrutura de pastas

```
index.html                     página principal (é o arquivo que abre no navegador)
assets/img/                    logos da CertDox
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
