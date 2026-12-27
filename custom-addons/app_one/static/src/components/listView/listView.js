/* @odoo-module */

//Similar to the use state 
import { Component , useState } from "@odoo/owl";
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
        this.loadRecords()
    }
    async loadRecords(){
        // model u want to fetch from , domain , fields
        const result = await this.orm.searchRead("property", [] , [])
        this.state.records = result
    }
}

registry.category("actions").add("app_one.action_list_view" , ListViewAction)