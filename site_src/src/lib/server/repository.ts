import { readFileSync } from 'node:fs';

/** A file of this repository, at build time. The build runs in site_src, one level below the root. */
export const readRepoFile = (path: string) => readFileSync(`../${path}`, 'utf-8');
export const readRepoJson = (path: string) => JSON.parse(readRepoFile(path));
