'use client'
import {createApi} from './api-client'
import {useEffect,useRef} from 'react'
export default function Page(){
 const host=useRef(null)
 useEffect(()=>{
   let active=true,cleanup
   async function load(){
     await import('../public/icons.js')
     await import('../public/engine.js')
     const {mount}=await import('../workspace.js')
     if(active)cleanup=mount(host.current, createApi())
   }
   load()
   return ()=>{active=false;cleanup?.()}
 },[])
 return <div ref={host}>Opening TraceLearn…</div>
}
