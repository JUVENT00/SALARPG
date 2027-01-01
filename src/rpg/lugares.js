// Onde cada um senta. 0 a 4 de um lado, 5 a 9 do outro, 10 é o mestre na cabeceira. Dentro da cadeira, +z é pra mesa.
export const MESA_Y = .7605, CX = .86, ZS = [-1.52, -.76, 0, .76, 1.52], MESTRE = 10;
export const lugar = s => s === MESTRE ? { x: 0, z: -2.5, lado: 0, ry: 0 } : s < 5 ? { x: -CX, z: ZS[s], lado: -1, ry: Math.PI / 2 } : { x: CX, z: ZS[s - 5], lado: 1, ry: -Math.PI / 2 };
/** ponto da cadeira -> ponto da sala */
export const praSala = (s, x, y, z, o = []) => { const l = lugar(s); if (s === MESTRE) { o[0] = x; o[1] = y; o[2] = z + l.z; } else if (l.lado < 0) { o[0] = z + l.x; o[1] = y; o[2] = -x + l.z; } else { o[0] = -z + l.x; o[1] = y; o[2] = x + l.z; } return o; };
/** ponto da sala -> ponto da cadeira */
export const praCadeira = (s, x, y, z, o = []) => { const l = lugar(s); if (s === MESTRE) { o[0] = x; o[1] = y; o[2] = z - l.z; } else if (l.lado < 0) { o[0] = -(z - l.z); o[1] = y; o[2] = x - l.x; } else { o[0] = z - l.z; o[1] = y; o[2] = -(x - l.x); } return o; };
