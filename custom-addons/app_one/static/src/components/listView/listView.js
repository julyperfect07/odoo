/* @odoo-module */

//Similar to the use state 
import { Component , useState, onWillUnmount } from "@odoo/owl";
import {registry} from "@web/core/registry"
// use service to fetch data from an orm
import {useService} from "@web/core/utils/hooks"

export class ListViewAction extends Component{
    static template = "app_one.ListView"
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
}

registry.category("actions").add("app_one.action_list_view" , ListViewAction)