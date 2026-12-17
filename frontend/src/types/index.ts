export type User = { id:number; email:string; role:'admin'|'analyst'|'viewer'; active:boolean; created_at:string }
export type Provider = { ruc:string; name:string|null; department:string|null; province:string|null; district:string|null; ubigeo:string|null; sanctions_count:number }
export type Sanction = { id:number; ruc?:string; resolution:string|null; infraction:string; category:string|null; label_status:string; manual_validation:string; is_ground_truth:boolean; source_item:string|null; origin_type:string|null; period:string|null; start_date:string|null; end_date:string|null; duration:number|null; fine_amount:string|number|null }
export type Page<T> = { items:T[]; total:number; page:number; page_size:number; pages:number }
export type Summary = { providers_total:number; sanctions_total:number; validated_ground_truth_total:number; pending_manual_validation_total:number; sanctions_with_start_date_total:number; fine_amount_sum:number|null; warning:string }
