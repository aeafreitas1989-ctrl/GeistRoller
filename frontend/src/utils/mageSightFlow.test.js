import {applyScrutinySuccesses, startMageSight, extendMageSightToScene} from './mageSightFlow';
import {getEffectTimer, isEffectExpired} from './effectDuration';
import {getEndScenePatch} from './sceneLifecycle';
test('scrutiny advances opacity layers without losing accumulated successes',()=>{
 const first=applyScrutinySuccesses(2,[{successes:0,target:3,complete:false}],3);
 expect(first[0].successes).toBe(2);
 const next=applyScrutinySuccesses(1,first,3);
 expect(next[0].complete).toBe(true);
 expect(next[1].target).toBe(2);
});
test('exceptional scrutiny carries surplus into next layer only when allowed',()=>{
 const first=applyScrutinySuccesses(5,[{successes:0,target:3,complete:false}],3,true);
 expect(first[0].complete).toBe(true);
 expect(first[1].complete).toBe(true);
});


test('Mage Sight has a Gnosis-minute timer, or a scene duration after extending',()=>{
 const clock={date:'1607-01-17',time:'13:08'};
 const sight=startMageSight({id:1,effect_key:'mage-sight'},4,clock);
 expect(sight.expires_at).toBe('1607-01-17T13:12:00.000Z');
 expect(getEffectTimer(sight,clock).label).toBe('4m remaining');
 expect(isEffectExpired(sight,{...clock,time:'13:12'})).toBe(true);
 expect(getEffectTimer({...sight,status:'expired'},{...clock,time:'13:10'}).label).toBe('2m remaining');
 const extended=extendMageSightToScene(sight);
 expect(extended.started_at).toBe(sight.started_at);
 expect(extended.expires_at).toBeNull();
 expect(getEffectTimer(extended,{...clock,time:'14:30'}).label).toBe('Until end of scene');
 expect(getEndScenePatch({character_type:'mage',active_spells:[extended]}).active_spells).toEqual([]);
 expect(startMageSight({id:2},4,{})).toBeNull();
});
