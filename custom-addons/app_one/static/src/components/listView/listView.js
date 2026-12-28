/* @odoo-module */

//Similar to the use state 
import { Component , useState, onWillUnmount } from "@odoo/owl";
import {registry} from "@web/core/registry"
// use service to fetch data from an orm
import {useService} from "@web/core/utils/hooks"
import { FormView } from "@app_one/components/formView/formView"

export class ListViewAction extends Component{
    static template = "app_one.ListView"
    static components = {FormView}
// first stage of the compnent life cycle is setup , here where u can setup ur component
    setup(){
        this.state = useState({
            "records" : []
        })
        // use service to fetch data from an orm
        this.orm = useService("orm")
        this.rpc = useService("rpc")
        this.loadRecords()
        this.intervalId = setInterval(() => {this.loadRecords()}, 5000)
        // so it doesnt crash when we leave the page and the interval is still running , so we clear the interval when we leave the page
        onWillUnmount(() => {clearInterval(this.intervalId)})
    }
    // async loadRecords(){
    //     // model u want to fetch from , domain , fields
    //     const result = await this.orm.searchRead("property", [] , [])
    //     this.state.records = result
    // }
     async loadRecords(){
        // model u want to fetch from , domain , fields
        const result = await this.rpc("/web/dataset/call_kw", {
            model: "property",
            method : "search_read",
            args : [[]],
            kwargs : {fields : ["id", "name" , "postcode" , "date_availability"]}
        })
        this.state.records = result
    }

    async createRecord(){
        await this.rpc("/web/dataset/call_kw", {
            model: "property",
            method : "create",
            args : [{
                name : "New Property",
                postcode : "12345",
                date_availability : "2023-01-01"
            }],
            kwargs : {}
        })
        this.loadRecords()
    }

    async deleteRecord(recordId){
        await this.rpc("/web/dataset/call_kw", {
            model: "property",
            method : "unlink",
            args : [[recordId]],
            kwargs : {}
        })
        this.loadRecords()
        
    }

    toggleCreateForm(){{
        this.state.showCreateForm = !this.state.showCreateForm
    }}

    onRecordCreated(){
        this.state.showCreateForm = false
        this.loadRecords()
    }
}

registry.category("actions").add("app_one.action_list_view" , ListViewAction)