<script setup lang="ts">
import {computed, onMounted, ref, watch} from 'vue'

type Slot={time:string;available:boolean}
type Equipment={id:string;name:string;slots:Slot[]}
type Reservation={id:string;deviceId:string;date:string;slot:string}
const day=ref('2030-05-10')
const devices=ref<Equipment[]>([])
const reservations=ref<Reservation[]>([])
const equipmentId=ref('')
const slot=ref('')
const loading=ref(false)
const submitting=ref(false)
const status=ref('')
const error=ref('')
const refreshError=ref('')
const availabilityCurrent=ref(false)
let loadedDay=''
let loadSequence=0
const selectedEquipment=computed(()=>devices.value.find(d=>d.id===equipmentId.value))
const selectedSlot=computed(()=>selectedEquipment.value?.slots.find(s=>s.time===slot.value))
const canBook=computed(()=>!!selectedSlot.value?.available&&!loading.value&&!submitting.value&&availabilityCurrent.value&&!!day.value)
const deviceName=(id:string)=>devices.value.find(d=>d.id===id)?.name||id

class RequestError extends Error {
  constructor(public code:number, message:string){super(message)}
}
async function responseError(response:Response):Promise<RequestError>{
  let detail=''
  try {
    const body=await response.json()
    detail=typeof body.message==='string'?body.message:typeof body.detail==='string'?body.detail:''
  }catch{/* A non-JSON gateway failure still has a status code. */}
  return new RequestError(response.status,detail||'Request failed (HTTP '+response.status+').')
}
async function getData<T>(url:string):Promise<T> {
  const response=await fetch(url,{cache:'no-store'})
  if(!response.ok) throw await responseError(response)
  return (await response.json()).data as T
}

async function refresh(clearMessage=true) {
  if(clearMessage){error.value='';status.value=''}
  const seq=++loadSequence
  const current=day.value
  loading.value=true
  availabilityCurrent.value=false
  refreshError.value=''
  try {
    if(!/^2030-05-(0[1-9]|[12][0-9]|3[01])$/.test(current))
      throw new RequestError(400,'Date must be within May 2030.')
    const query=encodeURIComponent(current)
    const [nextDevices,nextReservations]=await Promise.all([
      getData<Equipment[]>('/api/equipment?date='+query),
      getData<Reservation[]>('/api/reservations?date='+query)])
    if(seq!==loadSequence)return
    devices.value=nextDevices
    reservations.value=nextReservations
    loadedDay=current
    availabilityCurrent.value=true
    if(!nextDevices.some(d=>d.id===equipmentId.value)){equipmentId.value='';slot.value=''}
    else if(slot.value&&!selectedSlot.value?.available)slot.value=''
    if(clearMessage)status.value='Availability updated.'
  }catch(cause){
    if(seq!==loadSequence)return
    refreshError.value=cause instanceof RequestError&&cause.code<500
      ? cause.message : 'Could not load current availability. Check the connection and use Refresh to retry.'
    if(loadedDay!==current){devices.value=[];reservations.value=[];equipmentId.value='';slot.value=''}
  }finally{
    if(seq===loadSequence)loading.value=false
  }
}

async function book(){
  if(!canBook.value)return
  submitting.value=true;status.value='';error.value=''
  // Retain the user's selection on a transient POST failure; no optimistic state write.
  try {
    const response=await fetch('/api/reservations',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({deviceId:equipmentId.value,date:day.value,slot:slot.value})})
    if(response.status===409){
      error.value='Conflict: this time slot is already reserved. Choose an available slot.'
      await refresh(false)
      return
    }
    if(!response.ok)throw await responseError(response)
    const saved=(await response.json()).data as Reservation
    if(!saved?.id)throw new Error('Invalid response')
    status.value='Reservation confirmed.'
    await refresh(false)
  }catch(cause){
    error.value=cause instanceof RequestError&&cause.code<500
      ? cause.message : 'Booking could not be confirmed. Your selections are retained. Check availability or select Book again to retry.'
  }finally{submitting.value=false}
}
watch(day,()=>{slot.value=''; void refresh()})
watch(equipmentId,()=>{slot.value=''})
onMounted(()=>void refresh())
</script>

<template>
  <header class="hero">
    <div class="wrap">
      <div class="eyebrow">CAMPUS LAB • DEMO</div>
      <h1>Equipment reservations</h1>
      <p>Choose equipment and a time slot. Availability is shared by all devices.</p>
    </div>
  </header>
  <main class="wrap layout">
    <section aria-labelledby="availability-title" class="panel availability">
      <div class="section-heading"><div><h2 id="availability-title">Availability</h2><p>Browse daily time slots</p></div>
        <button type="button" @click="refresh()" :disabled="loading||submitting">Refresh</button></div>
      <div class="field"><label for="date">Date</label>
        <input id="date" type="date" v-model="day" min="2030-05-01" max="2030-05-31" :disabled="submitting" required /></div>
      <p v-if="refreshError" role="alert" class="error">{{refreshError}}</p>
      <p v-if="loading" role="status">Loading availability…</p>
      <div class="equipment-list">
        <article v-for="device in devices" :key="device.id" class="equipment-card">
          <h3>{{device.name}}</h3><p class="device-id">{{device.id}}</p>
          <ul class="slot-grid" :aria-label="device.name+' time slots'">
            <li v-for="entry in device.slots" :key="entry.time" :class="entry.available?'available':'reserved'">
              <strong>{{entry.time}}</strong>
              <span>{{entry.available?'Available':'Reserved'}}</span>
            </li>
          </ul>
        </article>
      </div>
    </section>
    <aside class="side">
    <section class="panel" aria-labelledby="booking-title">
      <h2 id="booking-title">New reservation</h2>
      <form @submit.prevent="book">
        <div class="field"><label for="equipment">Equipment</label><select id="equipment" v-model="equipmentId" :disabled="submitting||loading">
          <option value="" disabled>Select equipment</option><option v-for="device in devices" :key="device.id" :value="device.id">{{device.name}}</option>
        </select></div>
        <div class="field"><label for="slot">Time slot</label><select id="slot" v-model="slot" :disabled="!equipmentId||submitting||loading">
          <option value="" disabled>Select time</option><option v-for="entry in selectedEquipment?.slots" :key="entry.time" :value="entry.time" :disabled="!entry.available">{{entry.time}} · {{entry.available?'Available':'Reserved'}}</option>
        </select></div>
        <button type="submit" class="primary" :disabled="!canBook">{{submitting?'Booking…':'Book'}}</button>
      </form>
      <p v-if="error" role="alert" class="error">{{error}}</p>
      <p v-if="status" role="status" class="success">{{status}}</p>
    </section>
    <section class="panel" aria-labelledby="reservations-title">
      <h2 id="reservations-title">Reservations</h2><p class="muted">Shared reservations for {{day}}</p>
      <p v-if="!reservations.length" class="muted">No reservations.</p>
      <ul class="reservations">
        <li v-for="reservation in reservations" :key="reservation.id">
          <strong>{{deviceName(reservation.deviceId)}}</strong> <span>{{reservation.slot}}</span><small>{{reservation.deviceId}}</small>
        </li>
      </ul>
    </section>
    </aside>
  </main>
</template>
