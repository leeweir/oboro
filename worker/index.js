import wasm from './referee.wasm'
import {referee} from './judge.js'
import {leaderboard} from './leaderboard.js'

export default {fetch:leaderboard(referee(wasm))}
